"""Pydantic schemas — SQL"""
from pydantic import BaseModel
from typing import Optional, Any


class SQLGenerateRequest(BaseModel):
    dataset_id: str
    question: str
    session_id: str = "default"


class SQLGenerateResponse(BaseModel):
    sql: str
    explanation: str


class SQLExecuteRequest(BaseModel):
    dataset_id: str
    sql: str
    session_id: str = "default"


class SQLResult(BaseModel):
    columns: list[str]
    rows: list[list[Any]]
    row_count: int
    execution_time_ms: float


class SQLValidateRequest(BaseModel):
    sql: str


class SQLValidateResponse(BaseModel):
    valid: bool
    safe: bool
    error: Optional[str] = None
