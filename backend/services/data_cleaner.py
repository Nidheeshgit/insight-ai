"""
INSIGHT AI — Data Quality Service
"""
import pandas as pd
import numpy as np
from schemas.quality import QualityReport, ColumnQuality


def compute_quality_score(df: pd.DataFrame) -> float:
    """
    0-100 score.
    Deductions:
      - Missing values: up to -40
      - Duplicates:     up to -20
      - Empty columns:  -10 each (max -20)
      - Constant cols:  -5  each (max -10)
    """
    score = 100.0
    total_cells = df.shape[0] * df.shape[1]

    if total_cells > 0:
        missing_ratio = df.isnull().sum().sum() / total_cells
        score -= missing_ratio * 40

    if df.shape[0] > 0:
        dup_ratio = df.duplicated().sum() / df.shape[0]
        score -= dup_ratio * 20

    empty_cols = [c for c in df.columns if df[c].isnull().all()]
    score -= min(len(empty_cols) * 10, 20)

    const_cols = [c for c in df.columns if df[c].nunique(dropna=True) <= 1 and c not in empty_cols]
    score -= min(len(const_cols) * 5, 10)

    return max(0.0, round(score, 1))


def run_quality_analysis(dataset_id: str, df: pd.DataFrame) -> QualityReport:
    rows, cols = df.shape

    missing_values = {col: int(cnt) for col, cnt in df.isnull().sum().items()}
    missing_pct = {col: round(cnt / rows * 100, 2) if rows > 0 else 0.0
                   for col, cnt in missing_values.items()}

    duplicate_rows = int(df.duplicated().sum())
    empty_cols = [c for c in df.columns if df[c].isnull().all()]
    const_cols = [c for c in df.columns
                  if df[c].nunique(dropna=True) <= 1 and c not in empty_cols]
    dtypes = df.dtypes.astype(str).to_dict()

    # Per-column quality
    col_quality = []
    for col in df.columns:
        mc = missing_values[col]
        mp = missing_pct[col]
        uc = int(df[col].nunique(dropna=True))
        is_const = col in const_cols
        is_empty = col in empty_cols

        cq = 100.0
        if rows > 0:
            cq -= (mc / rows) * 50
        if is_const:
            cq -= 20
        if is_empty:
            cq = 0.0

        col_quality.append(ColumnQuality(
            column=col,
            dtype=dtypes[col],
            missing_count=mc,
            missing_pct=mp,
            unique_count=uc,
            is_constant=is_const,
            quality_score=max(0.0, round(cq, 1)),
        ))

    # Recommendations
    recs = []
    high_missing = [c for c, p in missing_pct.items() if p > 20]
    if high_missing:
        recs.append(f"Columns with >20% missing values: {', '.join(high_missing[:5])}. Consider imputation or removal.")
    if duplicate_rows:
        recs.append(f"{duplicate_rows} duplicate rows detected. Consider deduplication before analysis.")
    if empty_cols:
        recs.append(f"Empty columns detected: {', '.join(empty_cols)}. These can be safely removed.")
    if const_cols:
        recs.append(f"Constant-value columns: {', '.join(const_cols)}. These provide no analytical value.")
    if not recs:
        recs.append("Dataset quality looks good. No critical issues detected.")

    return QualityReport(
        dataset_id=dataset_id,
        quality_score=compute_quality_score(df),
        total_rows=rows,
        total_columns=cols,
        missing_values=missing_values,
        missing_percentage=missing_pct,
        duplicate_rows=duplicate_rows,
        empty_columns=empty_cols,
        constant_columns=const_cols,
        data_types=dtypes,
        recommendations=recs,
        column_quality=col_quality,
    )
