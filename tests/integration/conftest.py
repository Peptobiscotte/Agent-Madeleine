from unittest.mock import AsyncMock, Mock

import pytest
from langchain_core.messages import AIMessage

from src.agent import factory


@pytest.fixture
def notion(monkeypatch):
    client = Mock()
    client.data_sources.query = AsyncMock()
    client.pages.create = AsyncMock()
    send_email = Mock()
    monkeypatch.setattr("src.services.orders.send_email", send_email)
    yield client
    send_email.assert_not_called()
    client.pages.create.assert_not_called()


@pytest.fixture
def agent(monkeypatch, notion):
    """Build the real graph with a scripted chat model and fake credentials."""
    for name in ("STOCK", "CATALOG", "SALES", "ORDER"):
        monkeypatch.setenv(f"NOTION_{name}_DATA_SOURCE_ID", name)
    for name in ("LLM_PROVIDER", "LLM_MODEL", "SMTP_HOST", "SMTP_USERNAME", "SMTP_PASSWORD"):
        monkeypatch.setenv(name, "offline")
    monkeypatch.setenv("SMTP_FROM", "demo@example.org")
    monkeypatch.setenv("SMTP_PORT", "587")

    model = Mock()
    model.bind_tools.return_value = model
    model.ainvoke = AsyncMock()
    monkeypatch.setattr(factory, "get_llm", lambda *args: model)
    return factory.build_agent(notion), model


@pytest.fixture
def call_tool():
    def request(name, **args):
        return AIMessage(content="", tool_calls=[{
            "name": name, "args": args, "id": f"call-{name}",
        }])

    return request
