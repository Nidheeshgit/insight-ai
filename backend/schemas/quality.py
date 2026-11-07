"""Pydantic schemas — Quality"""
from pydantic import BaseModel
from typing import Optional


class ColumnQuality(BaseModel):
    column: str
    dtype: str
    missing_count: int
    missing_pct: float
    unique_count: int
    is_constant: bool
    quality_score: float


class QualityReport(BaseModel):
    dataset_id: str
    quality_score: float
    total_rows: int
    total_columns: int
    missing_values: dict[str, int]
    missing_percentage: dict[str, float]
    duplicate_rows: int
    empty_columns: list[str]
    constant_columns: list[str]
    data_types: dict[str, str]
    recommendations: list[str]
    column_quality: list[ColumnQuality]
