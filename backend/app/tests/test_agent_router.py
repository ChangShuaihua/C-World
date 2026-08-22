from app.agent.router import Route, extract_weather_city, route_question
from app.agent.tools import make_knowledge_tool


def test_extract_weather_city():
    assert extract_weather_city("今天北京的天气怎么样") == "北京"
    assert extract_weather_city("查询 Shanghai 温度") == "Shanghai"
    assert extract_weather_city("帮我写一段介绍") is None


def test_route_question():
    assert route_question("上海天气如何").route == Route.WEATHER
    assert route_question("公司报销规定", use_knowledge=True).route == Route.KNOWLEDGE
    assert route_question("写一首诗").route == Route.CHAT


def test_knowledge_tool_is_scoped_to_current_user():
    tool = make_knowledge_tool(42)

    assert tool.name == "knowledge_search"
    assert list(tool.args_schema.model_fields) == ["query"]
    assert tool.func.__closure__[0].cell_contents == 42
