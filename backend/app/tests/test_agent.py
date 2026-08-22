from types import SimpleNamespace

from langchain_core.documents import Document
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.schemas.chat import ChatRequest, StreamRequest
from app.services.rag.retriever import build_knowledge_system_prompt, format_context
from app.services.rag.splitter import get_splitter


def test_chat_request_defaults_to_plain_chat():
    payload = ChatRequest(message="你好")

    assert payload.message == "你好"
    assert payload.conversation_id is None
    assert payload.use_knowledge is False


def test_stream_request_accepts_knowledge_mode():
    payload = StreamRequest(message="总结文档", conversation_id=7, use_knowledge=True)

    assert payload.conversation_id == 7
    assert payload.use_knowledge is True


def test_knowledge_prompt_contains_sources_and_context():
    docs = [
        Document(
            page_content="退款周期为 7 个工作日。",
            metadata={"source": "policy.md"},
        ),
        Document(page_content="仅支持原路退回。", metadata={}),
    ]

    context = format_context(docs)
    prompt = build_knowledge_system_prompt("退款多久？", docs)

    assert "policy.md" in context
    assert "退款周期为 7 个工作日" in prompt
    assert "未" in context or "未知" in context


def test_splitter_returns_overlapping_chunks():
    splitter = get_splitter()
    text = "第一段内容。" * 120

    chunks = splitter.create_documents([text])

    assert len(chunks) > 1
    assert all(chunk.page_content for chunk in chunks)


def test_message_history_can_be_converted_to_langchain_messages():
    records = [
        SimpleNamespace(role="user", content="你好"),
        SimpleNamespace(role="assistant", content="你好，我是 C World。"),
    ]

    messages = [SystemMessage(content="system")]
    messages.extend(
        HumanMessage(content=item.content) if item.role == "user" else AIMessage(content=item.content)
        for item in records
    )

    assert isinstance(messages[0], SystemMessage)
    assert isinstance(messages[1], HumanMessage)
    assert messages[1].content == "你好"
    assert messages[2].content.startswith("你好，我是")
