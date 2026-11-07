"""
INSIGHT AI — Anomaly Detection routes with user ownership validation
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from schemas.anomaly import AnomalyRequest
from services.dataset_store import get_dataset
from services.anomaly_detector import detect_iqr_anomalies, detect_zscore_anomalies
from database.models import User
from auth.dependencies import get_optional_user

router = APIRouter()


@router.post("/anomaly/detect")
def detect_anomalies(
    request: AnomalyRequest,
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
        if request.method.lower() == "iqr":
            result = detect_iqr_anomalies(df, request.column)
        elif request.method.lower() == "zscore":
            result = detect_zscore_anomalies(df, request.column, request.threshold)
        else:
            raise HTTPException(400, detail="Method must be 'iqr' or 'zscore'.")
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))

    return result.model_dump()
