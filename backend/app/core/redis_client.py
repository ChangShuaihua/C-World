import redis

from app.config import settings

_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    """获取 Redis 客户端单例。"""
    global _client
    if _client is None:
        _client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _client
