"""
INSIGHT AI — Anomaly Detection Service (enhanced)
"""
import pandas as pd
import numpy as np
from schemas.anomaly import AnomalyResult, AnomalyRecord, NormalRange
from services.visualization_service import create_anomaly_chart


def _require_numeric(df: pd.DataFrame, column: str) -> None:
    if column not in df.columns:
        raise ValueError(f"Column '{column}' does not exist in dataset.")
    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"Column '{column}' must be numeric for anomaly detection.")


def detect_iqr_anomalies(df: pd.DataFrame, column: str) -> AnomalyResult:
    _require_numeric(df, column)
    series = df[column].dropna()

    if len(series) < 4:
        raise ValueError("At least 4 valid values are required for IQR detection.")

    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    mask = (df[column] < lower) | (df[column] > upper)
    anomaly_rows = df[mask].copy()

    records = []
    for idx, row in anomaly_rows.iterrows():
        val = float(row[column])
        reason = "Above upper limit" if val > upper else "Below lower limit"
        score = abs(val - (upper if val > upper else lower)) / (iqr if iqr != 0 else 1)
        records.append(AnomalyRecord(
            index=int(idx), value=val, reason=reason, score=round(float(score), 3)
        ))

    chart_json = None
    try:
        chart_json = create_anomaly_chart(df, column, lower, upper)
    except Exception:
        pass

    return AnomalyResult(
        method="IQR",
        column=column,
        normal_range=NormalRange(lower=round(lower, 4), upper=round(upper, 4)),
        anomaly_count=len(records),
        total_count=len(series),
        anomaly_percentage=round(len(records) / len(series) * 100, 2) if len(series) else 0,
        anomalies=records,
        chart_data=chart_json,
    )


def detect_zscore_anomalies(df: pd.DataFrame, column: str, threshold: float = 3.0) -> AnomalyResult:
    _require_numeric(df, column)
    series = df[column].dropna()

    if len(series) < 2:
        raise ValueError("At least 2 valid values are required for Z-score detection.")

    mean = float(series.mean())
    std = float(series.std())

    if std == 0 or np.isnan(std):
        return AnomalyResult(
            method="Z-score",
            column=column,
            normal_range=NormalRange(lower=mean, upper=mean),
            anomaly_count=0,
            total_count=len(series),
            anomaly_percentage=0.0,
            anomalies=[],
        )

    z_scores = (df[column] - mean) / std
    mask = z_scores.abs() > threshold
    anomaly_rows = df[mask].copy()

    lower = mean - threshold * std
    upper = mean + threshold * std

    records = []
    for idx, row in anomaly_rows.iterrows():
        val = float(row[column])
        z = float(z_scores.loc[idx])
        reason = f"Z-score {z:.2f} exceeds threshold ±{threshold}"
        records.append(AnomalyRecord(
            index=int(idx), value=val, reason=reason, score=round(abs(z), 3)
        ))

    chart_json = None
    try:
        chart_json = create_anomaly_chart(df, column, lower, upper)
    except Exception:
        pass

    return AnomalyResult(
        method="Z-score",
        column=column,
        normal_range=NormalRange(lower=round(lower, 4), upper=round(upper, 4)),
        anomaly_count=len(records),
        total_count=len(series),
        anomaly_percentage=round(len(records) / len(series) * 100, 2) if len(series) else 0,
        anomalies=records,
        chart_data=chart_json,
    )
