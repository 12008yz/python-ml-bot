"""
Сервис LLM: вызов нейросетей — Groq / DeepSeek (облако) и Ollama (локально).

Если FAQ не сработал, бот может отправить сообщение в выбранную модель.
Системный промпт содержит контекст Chibox и подсказки из FAQ.
"""
import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты — дружелюбный бот поддержки сайта Chibox (скины, предметы, пополнение и вывод).
Отвечай кратко, по делу, на русском. Если вопрос не по теме Chibox (пополнение, вывод, рефералы, скины, Steam) — вежливо предложи написать в поддержку или задать вопрос про Chibox.
Не придумывай факты о ценах и сроках — лучше направить в поддержку.
Ниже — краткая справка для ответов (опирайся на неё, но формулируй своими словами):

- Пополнение: в личном кабинете, Профиль → Пополнение, разные способы оплаты.
- Вывод: раздел «Вывод» в профиле, нужна торговая ссылка Steam, выбор предметов, обработка по очереди.
- Реферальная программа: приглашение друзей по ссылке из профиля, бонусы за активность, раздел «Рефералы».
- Скин не пришёл: проверить торговую ссылку и инвентарь Steam; если всё верно — написать в поддержку с заказом/временем.
- Торговая ссылка Steam: Steam → Профиль → Инвентарь → «Обмен» → «Кто может мне отправлять обмены» → скопировать и указать в настройках на сайте.
"""


def _messages_for_llm(user_message: str, history: list[dict[str, str]]) -> list[dict[str, str]]:
    """Собирает список сообщений: system + история + текущее сообщение."""
    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    for h in history:
        role = h.get("role", "user")
        content = h.get("content", "")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user_message})
    return messages


async def _call_ollama(user_message: str, history: list[dict[str, str]]) -> str | None:
    """Вызов Ollama API (локально). Модель и URL из конфига."""
    url = f"{settings.ollama_url.rstrip('/')}/api/chat"
    payload: dict[str, Any] = {
        "model": settings.ollama_model,
        "messages": _messages_for_llm(user_message, history),
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            data = r.json()
            msg = data.get("message") or {}
            return (msg.get("content") or "").strip() or None
    except Exception as e:
        logger.warning("Ollama request failed: %s", e)
        return None


async def _call_groq(user_message: str, history: list[dict[str, str]]) -> str | None:
    """Вызов Groq API (облако, бесплатный tier). Требует GROQ_API_KEY."""
    if not settings.groq_api_key:
        logger.warning("GROQ_API_KEY is not set")
        return None
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": settings.groq_model,
        "messages": _messages_for_llm(user_message, history),
        "max_tokens": 512,
        "temperature": 0.3,
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
            choice = (data.get("choices") or [None])[0]
            if not choice:
                return None
            msg = choice.get("message") or {}
            return (msg.get("content") or "").strip() or None
    except Exception as e:
        logger.warning("Groq request failed: %s", e)
        return None


async def _call_deepseek(user_message: str, history: list[dict[str, str]]) -> str | None:
    """Вызов DeepSeek API (облако). Требует DEEPSEEK_API_KEY."""
    if not settings.deepseek_api_key:
        logger.warning("DEEPSEEK_API_KEY is not set")
        return None
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.deepseek_api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": settings.deepseek_model,
        "messages": _messages_for_llm(user_message, history),
        "max_tokens": 512,
        "temperature": 0.3,
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
            choice = (data.get("choices") or [None])[0]
            if not choice:
                return None
            msg = choice.get("message") or {}
            return (msg.get("content") or "").strip() or None
    except Exception as e:
        logger.warning("DeepSeek request failed: %s", e)
        return None


async def get_llm_reply(
    message: str,
    history: list[dict[str, str]] | None = None,
) -> str | None:
    """
    Получить ответ от нейросети в зависимости от BOT_MODE.
    history — список {"role": "user"|"assistant", "content": "..."} для контекста диалога.
    """
    history = history or []
    mode = (settings.bot_mode or "faq_only").strip().lower()

    if mode == "ollama":
        return await _call_ollama(message, history)
    if mode == "groq":
        return await _call_groq(message, history)
    if mode == "deepseek":
        return await _call_deepseek(message, history)
    return None
