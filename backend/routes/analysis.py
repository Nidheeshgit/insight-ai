"""
INSIGHT AI — Analysis routes (with session memory & user authorization)
"""
import json
import uuid
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse

from schemas.analysis import AnalysisRequest, AnalysisResponse
from services.dataset_store import get_dataset, get_dataset_info
from services.history_store import save_analysis, get_history
from agents.analyst import DataAnalystAgent
from database.models import User
from auth.dependencies import get_optional_user
from core.logging_config import logger

router = APIRouter()


@router.post("/analyze")
def analyze_dataset(
    request: AnalysisRequest,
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
        agent = DataAnalystAgent(df, session_id=request.session_id)
        result = agent.ask(request.question)

        analysis_id = save_analysis(
            dataset_id=request.dataset_id,
            session_id=request.session_id,
            question=request.question,
            answer=result["answer"],
            user_id=user_id,
            chart=result.get("chart"),
            key_findings=result.get("key_findings", []),
            analysis_type=result.get("analysis_type", "general"),
        )

        return AnalysisResponse(
            success=True,
            question=request.question,
            answer=result["answer"],
            chart=result.get("chart"),
            analysis_type=result.get("analysis_type", "general"),
            key_findings=result.get("key_findings", []),
            session_id=request.session_id,
            analysis_id=analysis_id,
        )

    except Exception as exc:
        logger.error(f"Analysis failed: {exc}")
        raise HTTPException(500, detail=f"Analysis failed: {exc}")


@router.post("/analyze/stream")
def analyze_dataset_stream(
    request: AnalysisRequest,
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    try:
        df = get_dataset(request.dataset_id, user_id=user_id)
    except PermissionError as pe:
        raise HTTPException(403, detail=str(pe))
    except ValueError as exc:
        raise HTTPException(404, detail=str(exc))

    def generate():
        agent = DataAnalystAgent(df, session_id=request.session_id)
        full_text = []
        chart_json = None

        try:
            for chunk in agent.ask_stream(request.question):
                if "text" in chunk:
                    full_text.append(chunk["text"])
                    yield f"data: {json.dumps({'text': chunk['text']})}\n\n"
                elif "chart" in chunk:
                    chart_json = chunk["chart"]
                    yield f"data: {json.dumps({'chart': chunk['chart']})}\n\n"
                elif chunk.get("done"):
                    # Persist to history
                    answer = "".join(full_text)
                    try:
                        save_analysis(
                            dataset_id=request.dataset_id,
                            session_id=request.session_id,
                            question=request.question,
                            answer=answer,
                            user_id=user_id,
                            chart=chart_json,
                            key_findings=[],
                            analysis_type="general",
                        )
                    except Exception:
                        pass
                    yield "data: [DONE]\n\n"
        except Exception as exc:
            logger.error(f"Streaming error: {exc}")
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/analysis/history")
def analysis_history(
    session_id: str = Query(default=None),
    dataset_id: str = Query(default=None),
    limit: int = Query(default=50, le=200),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return get_history(user_id=user_id, session_id=session_id, dataset_id=dataset_id, limit=limit)
