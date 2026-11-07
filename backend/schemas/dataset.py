"""Pydantic schemas — Dataset"""
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    missing_count: int
    missing_pct: float
    unique_count: int
    sample_values: list[Any]


class UploadResponse(BaseModel):
    dataset_id: str
    filename: str
    rows: int
    columns: int
    column_names: list[str]
    column_types: dict[str, str]
    missing_values: int
    duplicate_rows: int
    file_size: int
    upload_time: str
    quality_score: float
    preview: list[dict[str, Any]]


class DatasetInfo(BaseModel):
    dataset_id: str
    filename: str
    rows: int
    columns: int
    column_names: list[str]
    column_types: dict[str, str]
    missing_values: int
    duplicate_rows: int
    file_size: int
    upload_time: str
    quality_score: float


class DatasetPreview(BaseModel):
    dataset_id: str
    rows: list[dict[str, Any]]
    total_rows: int
    columns: list[str]
