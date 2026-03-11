from fastapi import FastAPI

from app.api.routes import router as bot_router

app = FastAPI(title="Chibox Bot", version="0.1.0")

# Подключаем роутер: все эндпоинты из routes.py появятся в приложении.
# Префикс у роутера уже /api, поэтому маршрут будет POST /api/chat
app.include_router(bot_router)


@app.get("/health")
def health():
    return {"status": "ok"}
