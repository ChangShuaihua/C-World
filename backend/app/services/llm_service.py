from functools import lru_cache

from langchain_openai import ChatOpenAI

from app.config import settings


@lru_cache
def get_chat_model() -> ChatOpenAI:
    """返回对话 LLM(DeepSeek,走 OpenAI 兼容协议)。streaming 始终开启以复用实例。"""
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        temperature=settings.LLM_TEMPERATURE,
        streaming=True,
    )
