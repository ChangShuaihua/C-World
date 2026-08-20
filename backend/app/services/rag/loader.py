from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_core.documents import Document


def load_document(file_path: str) -> list[Document]:
    """按扩展名解析 PDF / Word / Markdown / TXT 为文档列表。"""
    suffix = Path(file_path).suffix.lower()

    if suffix == ".pdf":
        return PyPDFLoader(file_path).load()
    if suffix in (".docx", ".doc"):
        return Docx2txtLoader(file_path).load()

    # md / markdown / txt 等统一按 UTF-8 文本处理
    return TextLoader(file_path, encoding="utf-8").load()
