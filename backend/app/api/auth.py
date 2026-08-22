import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import create_access_token
from app.database import get_db
from app.schemas.auth import LoginRequest, ProfileUpdateRequest, RegisterRequest, TokenResponse, UserOut
from app.services.auth_service import authenticate_user, register_user, update_profile
from app.config import settings
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, payload.username, payload.password)
    return TokenResponse(token=create_access_token(user.id, user.token_version), user=user)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload.username, payload.password)
    return TokenResponse(token=create_access_token(user.id, user.token_version), user=user)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(payload: ProfileUpdateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return update_profile(db, user, payload.username, payload.current_password, payload.password, payload.avatar)


@router.post("/me/avatar", response_model=UserOut)
async def upload_avatar(file: UploadFile = File(...), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}
    suffix = allowed.get(file.content_type or "")
    if not suffix:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="头像只支持 JPG、PNG、WEBP 或 GIF 图片")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="头像不能超过 5MB")
    avatar_dir = Path(settings.UPLOAD_DIR).parent / "avatars"
    avatar_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{suffix}"
    (avatar_dir / filename).write_bytes(content)
    user.avatar = f"/media/avatars/{filename}"
    db.commit()
    db.refresh(user)
    return user
