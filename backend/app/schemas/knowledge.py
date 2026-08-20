from datetime import datetime

from pydantic import BaseModel, ConfigDict


class KnowledgeFileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    status: str
    chunk_count: int
    create_time: datetime
