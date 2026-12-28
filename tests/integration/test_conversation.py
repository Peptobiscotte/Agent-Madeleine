from unittest.mock import AsyncMock

from langchain_core.messages import AIMessage, ToolMessage

from src.interfaces.conversation import run_turn


async def test_model_failure_after_read(agent, notion, call_tool):
    """GIVEN a successful read followed by a model timeout
    WHEN the next message is sent
    THEN the failed turn is neither replayed nor displayed again.
    """
    graph, model = agent
    config = {"configurable": {"thread_id": "timeout"}}
    notion.data_sources.query.return_value = {"results": [], "has_more": False}
    model.ainvoke.side_effect = [
        call_tool("get_all_stocks"), TimeoutError("private details"),
        AIMessage(content="Bonjour"),
    ]
    failed = await run_turn(graph, config, "Vérifie mes stocks")
    following = await run_turn(graph, config, "Bonjour")
    assert "private details" not in failed[-1].text
    assert [message.text for message in following] == ["Bonjour"]
    assert notion.data_sources.query.await_count == 1


async def test_interrupted_order_tool(agent, monkeypatch, call_tool):
    """GIVEN a supplier tool that fails before returning its result
    WHEN the conversation continues
    THEN the pending call receives an error reply without a second order attempt.
    """
    graph, model = agent
    stock = dict(ingredient="Beurre", unit="kg", supplier="Laiterie",
                 supplier_email="demo@example.org")
    monkeypatch.setattr("src.tools.orders.find_stock", AsyncMock(return_value=stock))
    send = AsyncMock(side_effect=RuntimeError("unconfirmed"))
    monkeypatch.setattr("src.tools.orders.send_supplier_order", send)
    config = {"configurable": {"thread_id": "interrupted"}}
    model.ainvoke.side_effect = [
        call_tool("place_supplier_order", ingredient="Beurre", quantity=5, unit="kg"),
        AIMessage(content="Bonjour"),
    ]
    failed = await run_turn(graph, config, "Commande 5 kg de beurre")
    await run_turn(graph, config, "Bonjour")
    assert "Vérifie les envois" in failed[-1].text
    previous = model.ainvoke.call_args.args[0][-2]
    assert isinstance(previous, ToolMessage) and previous.status == "error"
    send.assert_awaited_once()
