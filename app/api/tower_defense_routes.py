from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    TDActionRequest,
    TDActionResponse,
    TDGetSessionResponse,
    TDStartSessionResponse,
)
from app.services.tower_defense_engine import engine


router = APIRouter(prefix="/tower-defense", tags=["tower-defense"])


@router.post("/session/start", response_model=TDStartSessionResponse)
def start_session() -> TDStartSessionResponse:
    """
    Создать новую сессию Tower Defense и вернуть её состояние.
    """
    state = engine.create_session()
    return TDStartSessionResponse(state=state.to_dict())  # type: ignore[arg-type]


@router.get("/session/{session_id}", response_model=TDGetSessionResponse)
def get_session(session_id: str) -> TDGetSessionResponse:
    """
    Получить текущее состояние сессии.
    """
    state = engine.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    return TDGetSessionResponse(state=state.to_dict())  # type: ignore[arg-type]


@router.post("/session/{session_id}/action", response_model=TDActionResponse)
def perform_action(session_id: str, payload: TDActionRequest) -> TDActionResponse:
    """
    Выполнить действие в сессии:
    - place_tower: x, y
    - advance: ticks
    """
    try:
        if payload.action_type == "place_tower":
            if payload.x is None or payload.y is None:
                raise HTTPException(status_code=400, detail="x and y are required for place_tower")
            state = engine.place_tower(session_id, payload.x, payload.y)
        else:
            ticks = payload.ticks or 1
            state = engine.advance(session_id, ticks=ticks)
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")

    return TDActionResponse(state=state.to_dict())  # type: ignore[arg-type]

