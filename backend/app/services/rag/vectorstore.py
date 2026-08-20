from __future__ import annotations

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from app.config import settings

_client: chromadb.PersistentClient | None = None


def get_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=settings.CHROMA_DIR)
    return _client


def get_collection_name(user_id: int) -> str:
    return f"user_{user_id}"


def get_vectorstore(embeddings: Embeddings, collection_name: str) -> Chroma:
    return Chroma(
        client=get_client(),
        collection_name=collection_name,
        embedding_function=embeddings,
    )


def add_chunks(
    embeddings: Embeddings,
    user_id: int,
    file_id: int,
    filename: str,
    chunks: list[Document],
) -> list[str]:
    """写入向量库,返回每个切片对应的向量 id。"""
    vectorstore = get_vectorstore(embeddings, get_collection_name(user_id))
    texts = [chunk.page_content for chunk in chunks]
    metadatas = [
        {"file_id": file_id, "chunk_index": i, "source": filename}
        for i in range(len(chunks))
    ]
    return vectorstore.add_texts(texts=texts, metadatas=metadatas)


def search(embeddings: Embeddings, user_id: int, query: str, k: int) -> list[Document]:
    vectorstore = get_vectorstore(embeddings, get_collection_name(user_id))
    return vectorstore.similarity_search(query, k=k)


def delete_by_file(user_id: int, file_id: int) -> None:
    try:
        collection = get_client().get_collection(get_collection_name(user_id))
        collection.delete(where={"file_id": file_id})
    except Exception:
        # 集合不存在等情况,忽略
        pass
