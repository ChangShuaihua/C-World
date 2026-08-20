from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_user_from_token
from app.database import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationCreate,
    ConversationOut,
    MessageOut,
)
from app.services import chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/conversations", response_model=ConversationOut)
def create_conversation(
    payload: ConversationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chat_service.create_conversation(db, user.id, payload.title)


@router.get("/conversations", response_model=list[ConversationOut])
def list_conversations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return chat_service.list_conversations(db, user.id)


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chat_service.get_messages(db, user.id, conversation_id)


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    answer, conversation_id = chat_service.chat_once(
        db, user.id, payload.message, payload.conversation_id, payload.use_knowledge
    )
    return ChatResponse(message=answer, conversation_id=conversation_id)


@router.get("/stream")
def chat_stream(
    message: str = Query(..., description="用户问题"),
    conversation_id: int | None = Query(None),
    use_knowledge: bool = Query(False),
    token: str | None = Query(None, description="EventSource 无法带 header,经 query 传 token"),
    db: Session = Depends(get_db),
):
    user = get_user_from_token(token, db) if token else None
    if user is None:
        raise HTTPException(status_code=401, detail="未登录")

    return StreamingResponse(
        chat_service.stream_chat(user.id, message, conversation_id, use_knowledge),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
