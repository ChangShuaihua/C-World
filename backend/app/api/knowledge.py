from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.core.deps import get_current_user
from app.database import get_db
from app.models.knowledge_file import KnowledgeFile
from app.models.user import User
from app.schemas.knowledge import KnowledgeFileOut
from app.services import knowledge_service

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/upload", response_model=KnowledgeFileOut)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"文件过大,最大支持 {settings.MAX_UPLOAD_MB}MB")
    knowledge_service.validate_upload(file.filename or "", file.content_type or "", content)
    record, file_path = knowledge_service.save_upload(db, user.id, file.filename or "upload", content)
    background_tasks.add_task(knowledge_service.process_file, record.id, user.id, file_path)
    return record


@router.get("/list", response_model=list[KnowledgeFileOut])
def list_files(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(KnowledgeFile)
        .filter(KnowledgeFile.user_id == user.id)
        .order_by(KnowledgeFile.create_time.desc())
        .all()
    )


@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return knowledge_service.delete_file(db, user.id, file_id)
