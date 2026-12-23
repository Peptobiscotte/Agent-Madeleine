import os
import chainlit as cl
from dotenv import load_dotenv

from src.agent.factory import build_agent
from src.integrations.notion import get_notion_client
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


@cl.set_starters
async def set_starters() -> list[cl.Starter]:
    """Suggest useful first questions for Madeleine."""
    return [
        cl.Starter(
            label="Vérifier mes stocks",
            message=(
                "Quels ingrédients sont sous leur seuil d’alerte ? "
                "Indique les quantités restantes et leurs unités."
            ),
        ),
        cl.Starter(
            label="Consulter mes ventes",
            message=(
                "Quels produits se sont le plus vendus sur la période "
                "disponible ? Précise les dates couvertes."
            ),
        ),
        cl.Starter(
            label="Simuler un nouveau prix",
            message=(
                "Quel serait l’effet d’une hausse de 10 centimes "
                "sur le prix de ma baguette ?"
            ),
        ),
        cl.Starter(
            label="Préparer une commande",
            message=(
                "Aide-moi à préparer une commande fournisseur. "
                "Demande-moi l’ingrédient, la quantité et l’unité, "
                "sans envoyer de mail pour le moment."
            ),
        ),
    ]


@cl.on_chat_start
async def on_chat_start() -> None:
    load_dotenv()
    client = get_notion_client(os.environ["NOTION_TOKEN"])

    try:
        graph = build_agent(client)
    except Exception:
        await client.aclose()
        raise

    cl.user_session.set("notion_client", client)
    cl.user_session.set("graph", graph)
    cl.user_session.set("previous_message_count", 0)

    config = {
        "configurable": {
            "thread_id": cl.user_session.get("id"),
        },
    }
    cl.user_session.set("graph_config", config)


@cl.on_message
async def on_message(message: cl.Message) -> None:
    content = message.content.strip()
    if not content:
        return

    graph = cl.user_session.get("graph")
    config = cl.user_session.get("graph_config")

    result = await graph.ainvoke(
        {"messages": [HumanMessage(content=content)]},
        config=config,
    )

    previous_count = cl.user_session.get("previous_message_count", 0)
    turn_messages = result["messages"][previous_count:]

    calls = {}

    for msg in turn_messages:
        if isinstance(msg, AIMessage):
            for call in msg.tool_calls:
                calls[call["id"]] = call

        elif isinstance(msg, ToolMessage):
            call = calls.get(msg.tool_call_id, {})

            async with cl.Step(
                name=msg.name or call.get("name", "Outil"),
                type="tool",
                show_input="json",
            ) as step:
                step.input = call.get("args", {})
                step.output = msg.content
                step.is_error = msg.status == "error"

    cl.user_session.set(
        "previous_message_count",
        len(result["messages"]),
    )

    response = result["messages"][-1]
    await cl.Message(content=response.text).send()


@cl.on_chat_end
async def on_chat_end() -> None:
    client = cl.user_session.get("notion_client")

    if client is not None:
        await client.aclose()
