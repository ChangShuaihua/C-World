import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from typing import Any

from langchain_core.messages import AIMessage, ToolMessage

from app.agent.tools import LANGCHAIN_TOOLS, make_knowledge_tool
from app.services.llm_service import get_chat_model


def resolve_tool_calls(messages: list[Any], user_id: int) -> tuple[list[Any], AIMessage, list[dict[str, Any]]]:
    """Ask the model for tool calls, execute approved tools, then return final-ready messages."""
    tools = [*LANGCHAIN_TOOLS, make_knowledge_tool(user_id)]
    model = get_chat_model().bind_tools(tools)
    response = model.invoke(messages)
    messages = [*messages, response]
    executions: list[dict[str, Any]] = []
    for call in response.tool_calls:
        tool = next((item for item in tools if item.name == call["name"]), None)
        if tool is None:
            result = {"error": f"unknown tool: {call['name']}"}
        else:
            try:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    result = pool.submit(tool.invoke, call["args"]).result(timeout=20)
            except TimeoutError:
                result = {"error": "工具执行超时"}
            except Exception as exc:
                result = {"error": str(exc)}
        executions.append({"name": call["name"], "arguments": call["args"], "result": result})
        messages.append(
            ToolMessage(
                content=json.dumps(result, ensure_ascii=False, default=str),
                tool_call_id=call["id"],
            )
        )
    return messages, response, executions
