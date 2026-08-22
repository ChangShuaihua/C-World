import uuid
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models.document_chunk import DocumentChunk
from app.models.knowledge_file import KnowledgeFile
from app.services.embedding_service import get_embeddings
from app.services.rag import vectorstore
from app.services.rag.loader import load_document
from app.services.rag.splitter import get_splitter

ALLOWED_SUFFIXES = {".pdf", ".docx", ".doc", ".md", ".markdown", ".txt"}
ALLOWED_TYPES = {".pdf": {"application/pdf"}, ".docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/octet-stream"}, ".doc": {"application/msword", "application/octet-stream"}, ".md": {"text/markdown", "text/plain", "application/octet-stream"}, ".markdown": {"text/markdown", "text/plain", "application/octet-stream"}, ".txt": {"text/plain", "application/octet-stream"}}


def validate_upload(filename: str, content_type: str, content: bytes) -> None:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail="不支持的文件类型")
    if content_type and content_type not in ALLOWED_TYPES[suffix]:
        raise HTTPException(status_code=400, detail="文件类型与扩展名不匹配")
    if not content:
        raise HTTPException(status_code=400, detail="文件不能为空")
    if suffix == ".pdf" and not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="PDF 文件内容无效")
    if suffix == ".docx" and not content.startswith(b"PK"):
        raise HTTPException(status_code=400, detail="DOCX 文件内容无效")


def save_upload(db: Session, user_id: int, filename: str, content: bytes) -> tuple[KnowledgeFile, str]:
    """保存上传文件并创建记录,返回 (记录, 落盘路径)。解析在后台任务中完成。"""
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {suffix}")

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}{suffix}"
    file_path = upload_dir / stored_name
    file_path.write_bytes(content)

    record = KnowledgeFile(user_id=user_id, filename=filename, status="processing", chunk_count=0)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record, str(file_path)


def process_file(file_id: int, user_id: int, file_path: str) -> None:
    """后台任务:解析 → 切片 → 向量化 → 入库 → 更新状态。使用独立会话。"""
    db = SessionLocal()
    try:
        record = db.get(KnowledgeFile, file_id)
        if record is None:
            return

        docs = load_document(file_path)
        chunks = get_splitter().split_documents(docs)

        embeddings = get_embeddings()
        vector_ids = vectorstore.add_chunks(embeddings, user_id, file_id, record.filename, chunks)

        for chunk, vector_id in zip(chunks, vector_ids):
            db.add(DocumentChunk(file_id=file_id, content=chunk.page_content, vector_id=vector_id))

        record.status = "done"
        record.chunk_count = len(chunks)
        db.commit()
    except Exception:
        db.rollback()
        record = db.get(KnowledgeFile, file_id)
        if record is not None:
            record.status = "failed"
            db.commit()
    finally:
        db.close()


def delete_file(db: Session, user_id: int, file_id: int) -> dict:
    record = db.get(KnowledgeFile, file_id)
    if not record or record.user_id != user_id:
        raise HTTPException(status_code=404, detail="文件不存在")

    vectorstore.delete_by_file(user_id, file_id)
    db.query(DocumentChunk).filter(DocumentChunk.file_id == file_id).delete()
    db.delete(record)
    db.commit()
    return {"ok": True}
