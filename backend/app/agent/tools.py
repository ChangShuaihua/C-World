from dataclasses import dataclass
from typing import Any, Callable

from langchain_core.tools import tool
from app.services.weather_service import get_weather
from app.services.rag.retriever import retrieve, format_context


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    handler: Callable[..., Any]


WEATHER_TOOL = ToolSpec("weather", "查询指定城市当前天气", get_weather)
TOOLS = {WEATHER_TOOL.name: WEATHER_TOOL}


@tool
def weather_tool(city: str) -> dict:
    """查询指定城市的当前天气。参数 city 必须是城市名称。"""
    return get_weather(city)


LANGCHAIN_TOOLS = [weather_tool]


def make_knowledge_tool(user_id: int):
    @tool
    def knowledge_search(query: str) -> dict:
        """搜索当前用户私有知识库，返回与问题相关的资料片段。"""
        docs = retrieve(user_id, query)
        return {"context": format_context(docs), "count": len(docs)}

    return knowledge_search


def execute_tool(name: str, **arguments: Any) -> Any:
    tool = TOOLS.get(name)
    if tool is None:
        raise ValueError(f"未知工具: {name}")
    return tool.handler(**arguments)
