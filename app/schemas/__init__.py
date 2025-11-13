# ============================================
# app/schemas/__init__.py — Modèles de base pour l'API Konan
# ============================================
from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
    user_id: str | None = None

class ChatResponse(BaseModel):
    response: str
    source: str | None = None
