# python-ml

Chatbot backend for chibox-game.ru (FastAPI, FAQ + опциональная нейросеть).

## Режимы бота

Для **продакшена** (сайт chibox-game.ru):

- **faq_only** (по умолчанию) — только FAQ по ключевым словам + заглушка. Никаких ключей и внешних сервисов.
- **groq** — после FAQ вызывается нейросеть в облаке Groq. Бесплатный лимит, ключ берётся на [console.groq.com](https://console.groq.com). Удобно для прода: не нужно поднимать свою модель.
- **deepseek** — после FAQ вызывается нейросеть DeepSeek в облаке. Нужен API‑ключ из кабинета DeepSeek.

Ollama — только для **локальной разработки** на своём компьютере; на сервере сайта его не используют.

Настройка: скопируйте `.env.example` в `.env`. Для нейросети на проде:
- Groq: `BOT_MODE=groq` и `GROQ_API_KEY=...`
- DeepSeek: `BOT_MODE=deepseek` и `DEEPSEEK_API_KEY=...`

## Запуск

```bash
pip install -r requirements.txt
# Для Ollama: установите с ollama.com и выполните: ollama run llama3.2
uvicorn app.main:app --reload
```

- `POST /api/chat` — тело: `{"message": "текст", "history": [{"role": "user"|"assistant", "content": "..."}]}` (history опционально). Ответ: `{"reply": "...", "source": "faq"|"llm"|"fallback"}`.
- `GET /api/bot/status` — режим и модель.
- `GET /health` — проверка работы.
