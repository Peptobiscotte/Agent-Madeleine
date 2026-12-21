import asyncio
import json
import os

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ..agent.graph import build_graph
from ..agent.llm import get_llm


async def main() -> None:
    load_dotenv()
    llm_provider = os.environ["LLM_PROVIDER"]
    llm_model = os.environ["LLM_MODEL"]

    llm = get_llm(llm_provider, llm_model)
    graph = build_graph(llm)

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

        # L'historique contient aussi les échanges précédents : ne pas les recompter.
        turn_messages = result["messages"][previous_message_count:]
        previous_message_count = len(result["messages"])
        ai_messages = [msg for msg in turn_messages if isinstance(msg, AIMessage)]

        for msg in turn_messages:
            if isinstance(msg, AIMessage):
                for call in msg.tool_calls:
                    print(
                        f"[TOOL CALL] {call['name']} | id={call['id']} | "
                        f"args={json.dumps(call['args'], ensure_ascii=False)}"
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
                f" (partiel : {len(usages)}/{len(ai_messages)} appels renseignés)"
                if len(usages) < len(ai_messages)
                else ""
            )
            print(
                f"[TOKENS] Échange courant{coverage} | "
                f"Entrée : {input_tokens} | Sortie : {output_tokens} | Total : {total_tokens}"
            )
        else:
            print("[TOKENS] Échange courant : métriques indisponibles.")
        # print("\n\n", result["messages"], "\n\n")


if __name__ == "__main__":
    asyncio.run(main())
