"""
Схемы запроса и ответа для чат-бота.

Pydantic проверяет, что пришедший JSON совпадает с этими моделями.
"""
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
