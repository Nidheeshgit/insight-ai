"""
INSIGHT AI — Data Quality routes with user ownership validation
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from services.dataset_store import get_dataset
from services.data_cleaner import run_quality_analysis
from database.models import User
from auth.dependencies import get_optional_user

router = APIRouter()


@router.get("/quality/{dataset_id}")
def get_quality_report(
    dataset_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        df = get_dataset(dataset_id, user_id=user_id)
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
    except ValueError as exc:
        raise HTTPException(404, detail=str(exc))

    report = run_quality_analysis(dataset_id, df)
    return report.model_dump()
