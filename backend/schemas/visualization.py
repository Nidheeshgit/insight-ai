"""Pydantic schemas — Visualization"""
from pydantic import BaseModel
from typing import Optional


class VisualizeRequest(BaseModel):
    dataset_id: str
    chart_type: str               # bar|line|pie|scatter|histogram|box|hbar
    x_column: str
    y_column: str
    title: Optional[str] = None
    color_column: Optional[str] = None


class VisualizeResponse(BaseModel):
    chart_json: str
    title: str


class ColumnGroups(BaseModel):
    numeric: list[str]
    categorical: list[str]
    datetime: list[str]
