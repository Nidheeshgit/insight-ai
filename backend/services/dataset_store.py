"""
INSIGHT AI — Persistent Dataset Store
Saves parquet files to disk + metadata in database with strict multi-user authorization.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd
from sqlalchemy.orm import Session

from core.config import STORAGE_DIR
from core.logging_config import logger
from database.models import DatasetRecord, engine as _engine


def _parquet_path(dataset_id: str) -> Path:
    return STORAGE_DIR / f"{dataset_id}.parquet"


def _record_to_dict(r: DatasetRecord) -> dict:
    return {
        "dataset_id":    r.dataset_id,
        "user_id":       r.user_id,
        "filename":      r.filename,
        "rows":          r.rows,
        "columns":       r.columns,
        "column_names":  json.loads(r.column_names),
        "column_types":  json.loads(r.column_types),
        "file_size":     r.file_size,
        "missing_values": r.missing_values,
        "duplicate_rows": r.duplicate_rows,
        "quality_score": r.quality_score,
        "session_id":    r.session_id,
        "upload_time":   r.upload_time,
    }


def save_dataset(
    dataset_id: str,
    df: pd.DataFrame,
    filename: str,
    file_size: int,
    user_id: str,
    session_id: Optional[str] = None,
    quality_score: float = 100.0,
) -> dict:
    """Persist DataFrame to parquet and store metadata in database associated with user_id."""
    if not user_id:
        raise ValueError("User authentication required to save a dataset.")

    path = _parquet_path(dataset_id)
    df.to_parquet(path, index=False)

    col_names = df.columns.tolist()
    col_types = df.dtypes.astype(str).to_dict()

    record = DatasetRecord(
        dataset_id=dataset_id,
        user_id=user_id,
        filename=filename,
        rows=int(df.shape[0]),
        columns=int(df.shape[1]),
        column_names=json.dumps(col_names),
        column_types=json.dumps(col_types),
        file_size=file_size,
        missing_values=int(df.isnull().sum().sum()),
        duplicate_rows=int(df.duplicated().sum()),
        quality_score=round(quality_score, 1),
        session_id=session_id,
        upload_time=datetime.now(timezone.utc).isoformat(),
    )

    with Session(_engine) as session:
        session.merge(record)
        session.commit()

    logger.info(f"Saved dataset {dataset_id} for user {user_id} ({df.shape[0]}r × {df.shape[1]}c)")
    return _record_to_dict(record)


def get_dataset(dataset_id: str, user_id: str) -> pd.DataFrame:
    """Load DataFrame from parquet, strictly verifying user ownership (fail-closed)."""
    if not user_id:
        raise PermissionError("Access denied: User authentication required.")

    with Session(_engine) as session:
        record = session.get(DatasetRecord, dataset_id)
        if not record:
            raise ValueError(f"Dataset '{dataset_id}' not found.")
        if not record.user_id or record.user_id != user_id:
            raise PermissionError("Access denied: You do not have permission to view this dataset.")

    path = _parquet_path(dataset_id)
    if not path.exists():
        raise ValueError(f"Dataset '{dataset_id}' data file not found on disk.")
    return pd.read_parquet(path)


def get_dataset_info(dataset_id: str, user_id: str) -> dict:
    """Return metadata dict for a dataset, strictly validating ownership (fail-closed)."""
    if not user_id:
        raise PermissionError("Access denied: User authentication required.")

    with Session(_engine) as session:
        record = session.get(DatasetRecord, dataset_id)
        if not record:
            raise ValueError(f"Dataset '{dataset_id}' not found.")
        if not record.user_id or record.user_id != user_id:
            raise PermissionError("Access denied: You do not have permission to view this dataset.")
        return _record_to_dict(record)


def list_datasets(user_id: str, session_id: Optional[str] = None) -> list[dict]:
    """Return dataset metadata strictly filtered by user_id."""
    if not user_id:
        return []
    with Session(_engine) as session:
        query = session.query(DatasetRecord).filter(DatasetRecord.user_id == user_id)
        if session_id:
            query = query.filter(DatasetRecord.session_id == session_id)
        records = query.order_by(DatasetRecord.upload_time.desc()).all()
        return [_record_to_dict(r) for r in records]


def delete_dataset(dataset_id: str, user_id: str) -> bool:
    """Remove parquet file and metadata with strict ownership check (fail-closed)."""
    if not user_id:
        raise PermissionError("Access denied: User authentication required.")

    with Session(_engine) as session:
        record = session.get(DatasetRecord, dataset_id)
        if not record:
            return False
        if not record.user_id or record.user_id != user_id:
            raise PermissionError("Access denied: You do not have permission to delete this dataset.")

        session.delete(record)
        session.commit()

    path = _parquet_path(dataset_id)
    if path.exists():
        path.unlink()

    logger.info(f"Deleted dataset {dataset_id} by user {user_id}")
    return True
