import json
import logging

from fastapi import HTTPException
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models.conversation import Conversation
from app.models.message import Message
from app.services.llm_service import get_chat_model
from app.services.rag.retriever import SYSTEM_PROMPT, build_knowledge_system_prompt, retrieve

logger = logging.getLogger(__name__)
DEFAULT_TITLE = "新对话"


def create_conversation(db: Session, user_id: int, title: str | None = None) -> Conversation:
    conv = Conversation(user_id=user_id, title=title or DEFAULT_TITLE)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


def rename_conversation(db: Session, user_id: int, conversation_id: int, title: str) -> Conversation:
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    conv.title = title[:100] or DEFAULT_TITLE
    db.commit()
    db.refresh(conv)
    return conv


def delete_conversation(db: Session, user_id: int, conversation_id: int) -> None:
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    db.query(Message).filter(Message.conversation_id == conversation_id).delete()
    db.delete(conv)
    db.commit()
    logger.info("删除会话: user_id=%s conversation_id=%s", user_id, conversation_id)


def list_conversations(db: Session, user_id: int) -> list[Conversation]:
    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.create_time.desc())
        .all()
    )


def get_messages(db: Session, user_id: int, conversation_id: int) -> list[Message]:
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.create_time.asc())
        .all()
    )


def _ensure_conversation(db: Session, user_id: int, conversation_id: int | None) -> Conversation:
    if conversation_id is None:
        return create_conversation(db, user_id)
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="会话不存在")
    return conv


def _maybe_set_title(db: Session, conv: Conversation, question: str) -> None:
    if conv.title == DEFAULT_TITLE:
        conv.title = question[:20]


def _build_messages(
    db: Session,
    user_id: int,
    conversation_id: int,
    question: str,
    use_knowledge: bool,
) -> list:
    """组装 LLM 消息:system + 历史消息(含当前用户问题)。"""
    if use_knowledge:
        docs = retrieve(user_id, question)
        system_content = build_knowledge_system_prompt(question, docs)
    else:
        system_content = SYSTEM_PROMPT

    messages: list = [SystemMessage(content=system_content)]

    # 只取最近 N 轮历史,避免长对话爆 token(一轮=user+assistant 两条)
    max_messages = settings.MAX_HISTORY_TURNS * 2
    recent = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.create_time.desc())
        .limit(max_messages)
        .all()
    )
    history = list(reversed(recent))

    for m in history:
        if m.role == "user":
            messages.append(HumanMessage(content=m.content))
        else:
            messages.append(AIMessage(content=m.content))
    return messages


def chat_once(
    db: Session,
    user_id: int,
    question: str,
    conversation_id: int | None,
    use_knowledge: bool,
) -> tuple[str, int]:
    """非流式问答,返回 (回答, 会话 id)。"""
    conv = _ensure_conversation(db, user_id, conversation_id)
    db.add(Message(conversation_id=conv.id, role="user", content=question))
    db.flush()

    messages = _build_messages(db, user_id, conv.id, question, use_knowledge)
    answer = get_chat_model().invoke(messages).content

    db.add(Message(conversation_id=conv.id, role="assistant", content=answer))
    _maybe_set_title(db, conv, question)
    db.commit()
    return answer, conv.id


def stream_chat(user_id: int, question: str, conversation_id: int | None, use_knowledge: bool):
    """SSE 流式问答生成器。每次生成器运行使用独立数据库会话。"""

    def event_stream():
        db = SessionLocal()
        try:
            conv = _ensure_conversation(db, user_id, conversation_id)
            db.add(Message(conversation_id=conv.id, role="user", content=question))
            db.commit()

            messages = _build_messages(db, user_id, conv.id, question, use_knowledge)
            llm = get_chat_model()

            full = ""
            for chunk in llm.stream(messages):
                token = chunk.content or ""
                if token:
                    full += token
                    yield f"data: {json.dumps({'delta': token}, ensure_ascii=False)}\n\n"

            db.add(Message(conversation_id=conv.id, role="assistant", content=full))
            _maybe_set_title(db, conv, question)
            db.commit()
            yield "data: [DONE]\n\n"
        finally:
            db.close()

    return event_stream()
