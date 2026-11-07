"""
INSIGHT AI — Dataset routes with multi-user isolation
"""
import io
import uuid
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Query, Depends

import pandas as pd

from services.dataset_store import (
    save_dataset, get_dataset, get_dataset_info, list_datasets, delete_dataset
)
from services.data_cleaner import compute_quality_score
from core.config import MAX_FILE_SIZE_MB, ALLOWED_EXTENSIONS
from core.logging_config import logger
from database.models import User
from auth.dependencies import get_optional_user

router = APIRouter()

MAX_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


@router.post("/upload", response_model=None)
async def upload_dataset(
    file: UploadFile = File(...),
    session_id: str = "default",
    current_user: Optional[User] = Depends(get_optional_user),
):
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, detail=f"File type '.{ext}' is not supported. Upload CSV, XLSX, or XLS.")

    contents = await file.read()
    if len(contents) > MAX_BYTES:
        raise HTTPException(413, detail=f"File exceeds {MAX_FILE_SIZE_MB}MB limit.")

    try:
        if ext == "csv":
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
    except Exception as exc:
        raise HTTPException(400, detail=f"Failed to parse file: {exc}")

    if df.empty:
        raise HTTPException(400, detail="Uploaded file contains no data.")

    df = df.replace([float("inf"), float("-inf")], float("nan"))

    dataset_id = str(uuid.uuid4())
    qs = compute_quality_score(df)
    user_id = current_user.id if current_user else None

    info = save_dataset(
        dataset_id=dataset_id,
        df=df,
        filename=file.filename,
        file_size=len(contents),
        user_id=user_id,
        session_id=session_id,
        quality_score=qs,
    )

    # Build JSON-safe preview
    preview_df = df.head(20).astype(object).where(pd.notna(df.head(20)), None)
    col_types = df.dtypes.astype(str).to_dict()

    logger.info(f"Uploaded dataset {dataset_id}: {file.filename} by user={user_id or 'anon'}")

    return {
        **info,
        "column_types": col_types,
        "preview": preview_df.to_dict(orient="records"),
    }


@router.get("/datasets")
def list_all_datasets(
    session_id: str = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    datasets = list_datasets(user_id=user_id, session_id=session_id)
    return datasets


@router.get("/datasets/{dataset_id}")
def get_dataset_details(
    dataset_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        return get_dataset_info(dataset_id, user_id=user_id)
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
    except ValueError as exc:
        raise HTTPException(404, detail=str(exc))


@router.get("/datasets/{dataset_id}/preview")
def preview_dataset(
    dataset_id: str,
    limit: int = Query(default=20, le=200),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        df = get_dataset(dataset_id, user_id=user_id)
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
    except ValueError as exc:
        raise HTTPException(404, detail=str(exc))

    subset = df.head(limit)
    safe = subset.astype(object).where(pd.notna(subset), None)
    return {
        "dataset_id": dataset_id,
        "columns": df.columns.tolist(),
        "rows": safe.to_dict(orient="records"),
        "total_rows": len(df),
    }


@router.delete("/datasets/{dataset_id}")
def remove_dataset(
    dataset_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        deleted = delete_dataset(dataset_id, user_id=user_id)
        if not deleted:
            raise HTTPException(404, detail="Dataset not found.")
        return {"success": True, "dataset_id": dataset_id}
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
