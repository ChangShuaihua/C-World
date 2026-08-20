from langchain_core.documents import Document

from app.config import settings
from app.services.embedding_service import get_embeddings
from app.services.rag import vectorstore

SYSTEM_PROMPT = """你是 C World 的智能助手,秉承「连接(Connect)、认知(Cognition)、创造(Create)」的理念。

回答规则:
1. 若提供了【知识库上下文】,请优先依据上下文准确回答,不要编造。
2. 若上下文不足以回答问题,请诚实说明,并基于你自身的知识补充。
3. 使用 Markdown 格式输出,条理清晰、简洁。
"""


def retrieve(user_id: int, query: str, top_k: int | None = None) -> list[Document]:
    top_k = top_k or settings.RETRIEVAL_TOP_K
    embeddings = get_embeddings()
    return vectorstore.search(embeddings, user_id, query, top_k)


def format_context(docs: list[Document]) -> str:
    parts = []
    for doc in docs:
        source = doc.metadata.get("source", "未知")
        parts.append(f"[来源: {source}]\n{doc.page_content}")
    return "\n\n---\n\n".join(parts)


def build_knowledge_system_prompt(query: str, docs: list[Document]) -> str:
    context = format_context(docs)
    return f"{SYSTEM_PROMPT}\n\n【知识库上下文】\n{context}"
