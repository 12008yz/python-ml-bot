"""
Маршруты API бота.

Роутер подключается в main.py с префиксом /api → POST /api/chat.
"""
from fastapi import APIRouter

from app.api.schemas import ChatRequest, ChatResponse
from app.config import settings
from app.services.bot_service import get_reply

router = APIRouter(prefix="/api", tags=["bot"])


@router.get("/bot/status")
def bot_status() -> dict:
    """Текущий режим бота и модель LLM (без секретов)."""
    mode = (settings.bot_mode or "faq_only").strip().lower()
    info: dict = {"bot_mode": mode}
    if mode == "ollama":
        info["ollama_url"] = settings.ollama_url
        info["ollama_model"] = settings.ollama_model
    elif mode == "groq":
        info["groq_configured"] = bool(settings.groq_api_key)
        info["groq_model"] = settings.groq_model
    elif mode == "deepseek":
        info["deepseek_configured"] = bool(settings.deepseek_api_key)
        info["deepseek_model"] = settings.deepseek_model
    return info


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Принимает сообщение и опциональную историю диалога.
    Ответ: FAQ по ключам → LLM (Ollama/Groq) → заглушка.
    """
    history = None
    if request.history:
        history = [{"role": m.role, "content": m.content} for m in request.history]
    reply_text, source = await get_reply(request.message, history)
    return ChatResponse(reply=reply_text, source=source)
