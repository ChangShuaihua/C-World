from functools import lru_cache

from langchain_core.embeddings import Embeddings

from app.config import settings


@lru_cache
def get_embeddings() -> Embeddings:
    """返回 Embedding 模型。local=本地 bge;openai=OpenAI 兼容接口。"""
    if settings.EMBEDDING_PROVIDER == "openai":
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.EMBEDDING_API_KEY or settings.LLM_API_KEY,
            base_url=settings.EMBEDDING_BASE_URL or settings.LLM_BASE_URL,
        )

    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
