"""
Маршруты API бота.

Роутер — это группа эндпоинтов. Её потом подключают в main.py
к приложению FastAPI с префиксом, например /api, чтобы адреса стали /api/chat и т.д.
"""
from fastapi import APIRouter

from app.api.schemas import ChatRequest, ChatResponse
from app.services.bot_service import get_reply

router = APIRouter(prefix="/api", tags=["bot"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """
    Принимает сообщение пользователя, возвращает ответ бота.
    Логика: сначала FAQ по ключевым словам, если нет совпадения — общая заглушка.
    """
    reply_text = get_reply(request.message)
    return ChatResponse(reply=reply_text)
