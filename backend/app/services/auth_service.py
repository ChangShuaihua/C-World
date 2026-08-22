import logging

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.core.redis_client import get_redis
from app.core.security import hash_password, verify_password
from app.models.user import User

logger = logging.getLogger(__name__)


def _validate_password_strength(username: str, password: str) -> None:
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="密码至少需要 8 位")
    if not any(char.isalpha() for char in password) or not any(char.isdigit() for char in password):
        raise HTTPException(status_code=400, detail="密码必须同时包含字母和数字，可以包含符号")
    """密码强度校验:不能全数字、不能与用户名相同。"""
    if password.isdigit():
        raise HTTPException(status_code=400, detail="密码不能全为数字")
    if password.lower() == username.lower():
        raise HTTPException(status_code=400, detail="密码不能与用户名相同")


def _get_login_fail_key(username: str) -> str:
    return f"login_fail:{username.lower()}"


def _check_login_lock(username: str) -> None:
    """检查用户是否被登录锁定。"""
    try:
        r = get_redis()
        count = r.get(_get_login_fail_key(username))
        if count and int(count) >= settings.LOGIN_MAX_ATTEMPTS:
            ttl = r.ttl(_get_login_fail_key(username))
            raise HTTPException(
                status_code=429,
                detail=f"登录失败次数过多,请 {max(1, (ttl + 59) // 60)} 分钟后再试",
            )
    except HTTPException:
        raise
    except Exception:
        # Redis 不可用时降级为不限制,记录日志
        logger.warning("Redis 不可用,登录限流降级")


def _record_login_failure(username: str) -> None:
    """记录一次登录失败。"""
    try:
        r = get_redis()
        key = _get_login_fail_key(username)
        pipe = r.pipeline()
        pipe.incr(key)
        pipe.expire(key, settings.LOGIN_LOCK_MINUTES * 60)
        pipe.execute()
    except Exception:
        logger.warning("Redis 不可用,无法记录登录失败")


def _clear_login_failures(username: str) -> None:
    """登录成功后清除失败计数。"""
    try:
        get_redis().delete(_get_login_fail_key(username))
    except Exception:
        pass


def register_user(db: Session, username: str, password: str) -> User:
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
    _validate_password_strength(username, password)
    user = User(username=username, password=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("用户注册成功: %s (id=%s)", username, user.id)
    return user


def authenticate_user(db: Session, username: str, password: str) -> User:
    _check_login_lock(username)
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password):
        _record_login_failure(username)
        logger.info("登录失败: %s", username)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    _clear_login_failures(username)
    logger.info("用户登录成功: %s (id=%s)", username, user.id)
    return user


def update_profile(db: Session, user: User, username: str | None, current_password: str | None, password: str | None, avatar: str | None) -> User:
    if username is not None and username != user.username:
        if db.query(User).filter(User.username == username, User.id != user.id).first():
            raise HTTPException(status_code=400, detail="用户名已存在")
        user.username = username
    if password is not None:
        if not current_password or not verify_password(current_password, user.password):
            raise HTTPException(status_code=400, detail="当前密码不正确")
        _validate_password_strength(user.username, password)
        user.password = hash_password(password)
        user.token_version += 1
    if avatar is not None:
        user.avatar = avatar or None
    db.commit()
    db.refresh(user)
    return user
