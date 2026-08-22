import logging
from dataclasses import dataclass
from typing import Any

from app.agent.router import AgentRoute, Route
from app.agent.tools import execute_tool

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ToolExecution:
    name: str
    arguments: dict[str, Any]
    result: Any | None
    error: str | None = None


def execute_route(agent_route: AgentRoute) -> ToolExecution | None:
    if agent_route.route != Route.WEATHER or not agent_route.city:
        return None
    arguments = {"city": agent_route.city}
    try:
        return ToolExecution("weather", arguments, execute_tool("weather", **arguments))
    except Exception as exc:
        logger.warning("agent tool failed: name=weather city=%s error=%s", agent_route.city, exc)
        return ToolExecution("weather", arguments, None, str(exc))
