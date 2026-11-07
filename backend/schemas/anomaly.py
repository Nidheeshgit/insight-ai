"""Pydantic schemas — Anomaly Detection"""
from pydantic import BaseModel
from typing import Optional, Any


class AnomalyRequest(BaseModel):
    dataset_id: str
    column: str
    method: str = "iqr"          # "iqr" | "zscore"
    threshold: float = 3.0


class NormalRange(BaseModel):
    lower: float
    upper: float


class AnomalyRecord(BaseModel):
    index: int
    value: float
    reason: str
    score: float


class AnomalyResult(BaseModel):
    method: str
    column: str
    normal_range: NormalRange
    anomaly_count: int
    total_count: int
    anomaly_percentage: float
    anomalies: list[AnomalyRecord]
    chart_data: Optional[str] = None      # Plotly JSON
