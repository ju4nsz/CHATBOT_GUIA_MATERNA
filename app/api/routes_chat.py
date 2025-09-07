from fastapi import APIRouter, Depends
from app.core.utils.utils_auth import require_any_jwt
from app.schemas.chat import ChatRequest, ChatResponse
from sqlalchemy.orm import Session
from app.core.utils.utils_db import get_db
from app.core.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/ask", response_model=ChatResponse)
def chat_ask(
    payload: ChatRequest,
    claims: dict = Depends(require_any_jwt),
    db: Session = Depends(get_db),
):
    print(claims) # Info del usuario autenticado.
    svc = ChatService(db)
    reply, meta = svc.ask(claims["sub"], payload.message)
    return ChatResponse(reply=reply)