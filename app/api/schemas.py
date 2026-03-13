"""
Схемы запроса и ответа для API.

Pydantic проверяет, что пришедший JSON совпадает с этими моделями.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Одно сообщение в истории диалога (для контекста LLM)."""

    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    """Тело запроса: сообщение и опциональная история для контекста."""

    message: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessage] | None = Field(default=None, max_length=20)


class ChatResponse(BaseModel):
    """Тело ответа: текст бота и источник (faq / llm / fallback)."""

    reply: str
    source: str = Field(default="faq", description="faq | llm | fallback")


# ---------------- Tower Defense схемы ----------------


class TDPosition(BaseModel):
    x: int = Field(ge=0)
    y: int = Field(ge=0)


class TDTower(BaseModel):
    id: str
    position: TDPosition
    range: int
    damage: int


class TDEnemy(BaseModel):
    id: str
    pathIndex: int
    hp: int
    maxHp: int
    isAlive: bool


class TDGameState(BaseModel):
    sessionId: str
    width: int
    height: int
    path: list[TDPosition]
    spawn: TDPosition
    base: TDPosition
    towers: list[TDTower]
    enemies: list[TDEnemy]
    currentWave: int
    totalWaves: int
    baseHp: int
    baseMaxHp: int
    gold: int
    status: Literal["in_progress", "won", "lost"]
    wavesCompleted: int
    enemiesKilled: int
    towersBuilt: int
    reservedEnemies: int = 0


class TDStartSessionResponse(BaseModel):
    state: TDGameState


class TDGetSessionResponse(BaseModel):
    state: TDGameState


class TDPlaceTowerRequest(BaseModel):
    x: int = Field(ge=0)
    y: int = Field(ge=0)


class TDAdvanceRequest(BaseModel):
    ticks: int = Field(default=1, ge=1, le=10)


class TDActionRequest(BaseModel):
    """
    Унифицированное тело запроса действия.

    action_type:
      - place_tower — установка башни (x, y обязательны)
      - advance — продвинуть симуляцию на несколько тиков (ticks)
    """

    action_type: Literal["place_tower", "advance"] = Field(..., alias="actionType")
    x: Optional[int] = Field(default=None, ge=0)
    y: Optional[int] = Field(default=None, ge=0)
    ticks: int | None = Field(default=1, ge=1, le=10)


class TDActionResponse(BaseModel):
    state: TDGameState

