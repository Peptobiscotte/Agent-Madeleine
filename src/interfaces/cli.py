import asyncio
import json
import os

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ..agent.factory import build_agent
from ..integrations.notion import get_notion_client


async def main() -> None:
    load_dotenv()
    client = get_notion_client(os.environ["NOTION_TOKEN"])

    try:
        graph = build_agent(client)

        config = {"configurable": {"thread_id": "madeleine-cli"}}
        previous_message_count = 0

        while True:
            message = input("Madeleine > ")

            if message == "/quit":
                break

            if message.strip() == "":
                continue

            result = await graph.ainvoke(
                {"messages": [HumanMessage(content=message)]},
                config=config,
            )

            # Ne pas recompter les messages des échanges précédents.
            turn_messages = result["messages"][previous_message_count:]
            previous_message_count = len(result["messages"])
            ai_messages = [
                msg for msg in turn_messages if isinstance(msg, AIMessage)
            ]

            for msg in turn_messages:
                if isinstance(msg, AIMessage):
                    for call in msg.tool_calls:
                        arguments = json.dumps(
                            call["args"], ensure_ascii=False
                        )
                        print(
                            f"[TOOL CALL] {call['name']} | id={call['id']} | "
                            f"args={arguments}"
                        )
                elif isinstance(msg, ToolMessage):
                    print(
                        f"[TOOL RESULT] {msg.name or 'outil'} | "
                        f"id={msg.tool_call_id} | résultat={msg.content}"
                    )

            response = result["messages"][-1]
            print(response.text)

            tool_call_count = sum(len(msg.tool_calls) for msg in ai_messages)
            print(
                f"[DEBUG] Appels LLM : {len(ai_messages)} | "
                f"Appels d'outils : {tool_call_count}"
            )
            usages = [
                msg.usage_metadata
                for msg in ai_messages
                if msg.usage_metadata is not None
            ]
            if usages:
                input_tokens = sum(usage["input_tokens"] for usage in usages)
                output_tokens = sum(usage["output_tokens"] for usage in usages)
                total_tokens = sum(usage["total_tokens"] for usage in usages)
                coverage = (
                    f" (partiel : {len(usages)}/{len(ai_messages)} "
                    "appels renseignés)"
                    if len(usages) < len(ai_messages)
                    else ""
                )
                print(
                    f"[TOKENS] Échange courant{coverage} | "
                    f"Entrée : {input_tokens} | Sortie : {output_tokens} | "
                    f"Total : {total_tokens}"
                )
            else:
                print("[TOKENS] Échange courant : métriques indisponibles.")
            # print("\n\n", result["messages"], "\n\n")

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
