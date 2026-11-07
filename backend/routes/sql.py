"""
INSIGHT AI — SQL Workspace routes with user ownership validation
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from schemas.sql import (
    SQLGenerateRequest, SQLGenerateResponse,
    SQLExecuteRequest, SQLResult,
    SQLValidateRequest, SQLValidateResponse,
)
from services.dataset_store import get_dataset
from services.sql_service import validate_sql, execute_safe_sql, generate_sql_with_llm
from database.models import User
from auth.dependencies import get_optional_user
from core.logging_config import logger

router = APIRouter()


@router.post("/sql/validate")
def validate_sql_route(request: SQLValidateRequest):
    valid, safe, error = validate_sql(request.sql)
    return SQLValidateResponse(valid=valid, safe=safe, error=error)


@router.post("/sql/generate")
def generate_sql(
    request: SQLGenerateRequest,
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        df = get_dataset(request.dataset_id, user_id=user_id)
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
    except ValueError as exc:
        raise HTTPException(404, detail=str(exc))

    try:
        result = generate_sql_with_llm(df, request.question, table_name="dataset")
    except Exception as exc:
        logger.error(f"SQL generation failed: {exc}")
        raise HTTPException(500, detail=f"SQL generation failed: {exc}")

    return SQLGenerateResponse(**result)


@router.post("/sql/execute")
def execute_sql(
    request: SQLExecuteRequest,
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        df = get_dataset(request.dataset_id, user_id=user_id)
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
    except ValueError as exc:
        raise HTTPException(404, detail=str(exc))

    try:
        result = execute_safe_sql(df, request.sql, table_name="dataset")
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))
    except Exception as exc:
        logger.error(f"SQL execution error: {exc}")
        raise HTTPException(500, detail=f"SQL execution failed: {exc}")

    return SQLResult(**result)
