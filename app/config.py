"""
Конфигурация бота: режим ответов (FAQ / облачные LLM) и параметры.

Переменные окружения (или .env):
- BOT_MODE: faq_only | groq | deepseek | ollama — кто отвечает, если FAQ не сработал
- GROQ_API_KEY / GROQ_MODEL: настройки Groq (облако)
- DEEPSEEK_API_KEY / DEEPSEEK_MODEL: настройки DeepSeek (облако)
- OLLAMA_URL / OLLAMA_MODEL: Ollama (локально, только для разработки)
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Режим бота:
    # - faq_only — только FAQ;
    # - groq / deepseek — облако (прод);
    # - ollama — только локально/разработка.
    bot_mode: str = "faq_only"

    # Ollama (локально, бесплатно)
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # Groq (бесплатный API, быстрый)
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"

    # DeepSeek (облачный API)
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-chat"


settings = Settings()
