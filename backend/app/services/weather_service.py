import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import HTTPException


WEATHER_CODES = {
    0: "晴朗",
    1: "大致晴朗",
    2: "局部多云",
    3: "阴天",
    45: "雾",
    48: "冻雾",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "大毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    80: "阵雨",
    81: "中阵雨",
    82: "强阵雨",
    95: "雷暴",
}


def _get_json(url: str) -> dict:
    try:
        request = Request(url, headers={"User-Agent": "C-World/1.0"})
        with urlopen(request, timeout=8) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise HTTPException(status_code=502, detail="天气服务暂时不可用") from exc


def get_weather(city: str) -> dict:
    city = city.strip()
    if not city or len(city) > 80:
        raise HTTPException(status_code=400, detail="城市名称不能为空且不能超过 80 个字符")

    geo_query = urlencode({"name": city, "count": 1, "language": "zh", "format": "json"})
    geo = _get_json(f"https://geocoding-api.open-meteo.com/v1/search?{geo_query}")
    results = geo.get("results") or []
    if not results:
        raise HTTPException(status_code=404, detail=f"未找到城市：{city}")

    location = results[0]
    params = urlencode({
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
        "timezone": "auto",
    })
    weather = _get_json(f"https://api.open-meteo.com/v1/forecast?{params}")
    current = weather.get("current", {})
    code = current.get("weather_code")
    return {
        "city": location.get("name", city),
        "country": location.get("country"),
        "timezone": weather.get("timezone"),
        "time": current.get("time"),
        "condition": WEATHER_CODES.get(code, "未知天气"),
        "temperature_c": current.get("temperature_2m"),
        "feels_like_c": current.get("apparent_temperature"),
        "humidity_percent": current.get("relative_humidity_2m"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
        "source": "Open-Meteo",
    }
