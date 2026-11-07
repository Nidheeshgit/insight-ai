"""
INSIGHT AI — Visualization routes with user ownership validation
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from schemas.visualization import VisualizeRequest, VisualizeResponse, ColumnGroups
from services.dataset_store import get_dataset
from services.visualization_service import create_chart, get_column_groups
from database.models import User
from auth.dependencies import get_optional_user

router = APIRouter()


@router.post("/visualize")
def create_visualization(
    request: VisualizeRequest,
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
        chart_json = create_chart(
            df,
            request.chart_type,
            request.x_column,
            request.y_column,
            title=request.title,
            color_column=request.color_column,
        )
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc))

    title = request.title or f"{request.y_column} by {request.x_column}"
    return VisualizeResponse(chart_json=chart_json, title=title)


@router.get("/visualize/columns/{dataset_id}")
def get_columns_by_type(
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

    groups = get_column_groups(df)
    return ColumnGroups(**groups)
