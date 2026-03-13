from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as bot_router
from app.api.tower_defense_routes import router as td_router


app = FastAPI(title="Chibox Bot", version="0.1.0")

# Разрешаем запросы с фронтенда (localhost:5173) к python-ml
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bot_router)
app.include_router(td_router)


@app.get("/health")
def health():
    return {"status": "ok"}
