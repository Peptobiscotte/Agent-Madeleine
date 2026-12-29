import logging

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage


logger = logging.getLogger(__name__)


def _latest_turn(messages: list[BaseMessage]) -> list[BaseMessage]:
    for index in range(len(messages) - 1, -1, -1):
        if isinstance(messages[index], HumanMessage):
            return messages[index + 1:]
    return []


async def run_turn(graph, config: dict, text: str) -> list[BaseMessage]:
    """Return only this turn's messages. Never replay a failed graph invocation."""
    try:
        result = await graph.ainvoke({"messages": [HumanMessage(text)]}, config)
    except Exception as exc:
        logger.error("Conversation failed (%s)", type(exc).__name__)
        # A failed tool batch can leave the model's calls in the checkpoint
        # without their replies. Close them without executing any tool again.
        state = await graph.aget_state(config)
        turn = _latest_turn(state.values.get("messages", []))
        if turn and isinstance(turn[-1], AIMessage) and turn[-1].tool_calls:
            replies = [
                ToolMessage(
                    tool_call_id=call["id"], name=call["name"], status="error",
                    content="Opération interrompue. Résultat inconnu. Ne pas relancer.",
                )
                for call in turn[-1].tool_calls
            ]
            await graph.aupdate_state(config, {"messages": replies}, as_node="tools")

        message = "Je n’ai pas pu terminer cette demande."
        if any(
            call["name"] in {"place_supplier_order", "resume_supplier_order"}
            for msg in turn if isinstance(msg, AIMessage)
            for call in msg.tool_calls
        ):
            message += " Vérifie les envois et Notion avant toute nouvelle commande."
        return [AIMessage(content=message, response_metadata={"local_error": True})]

    return _latest_turn(result["messages"])
