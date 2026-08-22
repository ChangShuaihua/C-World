import re
from dataclasses import dataclass
from enum import StrEnum


class Route(StrEnum):
    CHAT = "chat"
    WEATHER = "weather"
    KNOWLEDGE = "knowledge"


@dataclass(frozen=True)
class AgentRoute:
    route: Route
    city: str | None = None


def extract_weather_city(question: str) -> str | None:
    if not re.search(r"天气|氣溫|气温|温度|多少度", question, re.IGNORECASE):
        return None
    prefix = re.split(r"天气|氣溫|气温|温度|多少度", question, maxsplit=1, flags=re.IGNORECASE)[0]
    prefix = re.sub(r"^(请问|请告诉我|告诉我|查询|查一下|今天|明天|当前|现在|目前)", "", prefix)
    prefix = re.sub(r"(今天|明天|当前|现在|目前|的)$", "", prefix).strip(" ，,：:？?。")
    match = re.search(r"([\u4e00-\u9fffA-Za-z·]{2,20})$", prefix)
    return match.group(1) if match else None


def route_question(question: str, use_knowledge: bool = False) -> AgentRoute:
    city = extract_weather_city(question)
    if city:
        return AgentRoute(Route.WEATHER, city)
    return AgentRoute(Route.KNOWLEDGE if use_knowledge else Route.CHAT)
