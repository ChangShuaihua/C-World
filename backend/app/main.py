import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import auth, chat, knowledge, tools
from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import setup_logging

# 数据库表结构由 Alembic 管理:首次启动前执行 `alembic upgrade head`。

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.APP_NAME)
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=str(Path(settings.UPLOAD_DIR).parent)), name="media")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

register_exception_handlers(app)

app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(chat.router, prefix=settings.API_PREFIX)
app.include_router(knowledge.router, prefix=settings.API_PREFIX)
app.include_router(tools.router, prefix=settings.API_PREFIX)


@app.get("/")
def root():
    return {"app": settings.APP_NAME, "docs": "/docs"}


@app.get("/health")
def health():
    """健康检查端点,供 Docker / K8s 探针使用。"""
    return {"status": "ok"}


@app.on_event("startup")
def on_startup():
    logger.info("C World 后端启动完成 | API prefix=%s", settings.API_PREFIX)
