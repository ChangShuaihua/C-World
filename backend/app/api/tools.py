from fastapi import APIRouter, Depends, Query

from app.core.deps import get_current_user
from app.models.user import User
from app.services.weather_service import get_weather

router = APIRouter(prefix="/tools", tags=["tools"])


@router.get("/weather")
def weather(city: str = Query(..., min_length=1, max_length=80), user: User = Depends(get_current_user)):
    """查询城市当前天气。需要登录，便于后续接入 Agent 工具调用。"""
    return get_weather(city)
