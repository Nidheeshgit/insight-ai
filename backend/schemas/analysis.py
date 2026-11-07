"""Pydantic schemas — Analysis"""
from pydantic import BaseModel
from typing import Optional, Any


class AnalysisRequest(BaseModel):
    dataset_id: str
    question: str
    session_id: str = "default"


class AnalysisResponse(BaseModel):
    success: bool
    question: str
    answer: str
    chart: Optional[str] = None
    analysis_type: str = "general"
    key_findings: list[str] = []
    session_id: str
    analysis_id: str


class HistoryItem(BaseModel):
    analysis_id: str
    dataset_id: str
    question: str
    answer: str
    chart: Optional[str] = None
    timestamp: str
    session_id: str
