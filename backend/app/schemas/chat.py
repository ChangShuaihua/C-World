from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ChatRequest(BaseModel):
    message: str
    conversation_id: int | None = None
    use_knowledge: bool = False


class StreamRequest(BaseModel):
    message: str
    conversation_id: int | None = None
    use_knowledge: bool = False


class ChatResponse(BaseModel):
    message: str
    conversation_id: int


class ConversationCreate(BaseModel):
    title: str | None = None


class ConversationRename(BaseModel):
    title: str


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    create_time: datetime


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    create_time: datetime
