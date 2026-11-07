"""
INSIGHT AI — Analysis history store with multi-user isolation.
"""
import uuid
import json
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session

from core.logging_config import logger
from database.models import AnalysisRecord, engine as _engine


def save_analysis(
    dataset_id: str,
    session_id: str,
    question: str,
    answer: str,
    user_id: str,
    chart: Optional[str] = None,
    key_findings: Optional[list[str]] = None,
    analysis_type: str = "general",
) -> str:
    if not user_id:
        raise ValueError("User ID is required to save analysis.")
    aid = str(uuid.uuid4())
    record = AnalysisRecord(
        analysis_id=aid,
        user_id=user_id,
        dataset_id=dataset_id,
        session_id=session_id,
        question=question,
        answer=answer,
        chart=chart,
        key_findings=json.dumps(key_findings or []),
        analysis_type=analysis_type,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    with Session(_engine) as session:
        session.add(record)
        session.commit()
    return aid


def get_history(
    user_id: str,
    session_id: Optional[str] = None,
    dataset_id: Optional[str] = None,
    limit: int = 50,
) -> list[dict]:
    """Return analysis history strictly isolated to the authenticated user."""
    if not user_id:
        return []
    with Session(_engine) as session:
        q = session.query(AnalysisRecord).filter(AnalysisRecord.user_id == user_id)
        if session_id:
            q = q.filter(AnalysisRecord.session_id == session_id)
        if dataset_id:
            q = q.filter(AnalysisRecord.dataset_id == dataset_id)
        records = q.order_by(AnalysisRecord.timestamp.desc()).limit(limit).all()

    result = []
    for r in records:
        result.append({
            "analysis_id":   r.analysis_id,
            "user_id":       r.user_id,
            "dataset_id":    r.dataset_id,
            "session_id":    r.session_id,
            "question":      r.question,
            "answer":        r.answer,
            "chart":         r.chart,
            "key_findings":  json.loads(r.key_findings or "[]"),
            "analysis_type": r.analysis_type,
            "timestamp":     r.timestamp,
        })
    return result
