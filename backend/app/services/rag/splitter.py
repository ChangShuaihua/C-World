from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings


def get_splitter() -> RecursiveCharacterTextSplitter:
    """中文友好的递归切分器,按段落/句读/标点逐级切分。"""
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
    )
