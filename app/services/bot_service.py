"""
Сервис бота: гибридная логика «сначала FAQ, потом LLM, иначе заглушка».

1. Если в FAQ есть ответ по ключевым словам — возвращаем его.
2. Иначе при включённом LLM (Ollama или Groq) запрашиваем ответ у нейросети.
3. Если LLM недоступен или не настроен — возвращаем общую заглушку.
"""
from app.config import settings
from app.services.faq import find_faq_answer
from app.services.llm import get_llm_reply

DEFAULT_REPLY = (
    "Пока я не нашёл подходящий ответ по вашему запросу.\n\n"
    "Попробуйте нажать одну из кнопок выше или спросить про пополнение, вывод, подписку, кейсы или торговую ссылку Steam.\n\n"
    "Написать в поддержку: support@chibox-game.ru, Telegram @chibox_official, VK chibox_game — ответим по любому вопросу."
)


async def get_reply(
    message: str,
    history: list[dict[str, str]] | None = None,
) -> tuple[str, str]:
    """
    Формирует ответ бота: FAQ → LLM (если настроен) → заглушка.
    Возвращает (текст ответа, источник: faq | llm | fallback).
    """
    answer = find_faq_answer(message)
    if answer is not None:
        return answer, "faq"

    # Нейросеть отключена: отвечаем только из FAQ или заглушкой
    # mode = (settings.bot_mode or "faq_only").strip().lower()
    # if mode in ("ollama", "groq", "deepseek"):
    #     llm_reply = await get_llm_reply(message, history or [])
    #     if llm_reply:
    #         return llm_reply, "llm"

    return DEFAULT_REPLY, "fallback"
