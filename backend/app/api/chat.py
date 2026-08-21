from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationCreate,
    ConversationOut,
    ConversationRename,
    MessageOut,
    StreamRequest,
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


@router.patch("/conversations/{conversation_id}", response_model=ConversationOut)
def rename_conversation(
    conversation_id: int,
    payload: ConversationRename,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chat_service.rename_conversation(db, user.id, conversation_id, payload.title)


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    chat_service.delete_conversation(db, user.id, conversation_id)
    return {"ok": True}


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


@router.post("/stream")
def chat_stream(
    payload: StreamRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """流式问答(POST + SSE)。token 走 Authorization header,避免 URL 泄露。"""
    return StreamingResponse(
        chat_service.stream_chat(user.id, payload.message, payload.conversation_id, payload.use_knowledge),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
