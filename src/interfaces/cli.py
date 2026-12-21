import asyncio
import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from ..agent.graph import build_graph
from ..agent.llm import get_llm


async def main() -> None:
    load_dotenv()
    llm_provider = os.environ["LLM_PROVIDER"]
    llm_model = os.environ["LLM_MODEL"]

    llm = get_llm(llm_provider, llm_model)
    graph = build_graph(llm)

    config = {"configurable": {"thread_id": "madeleine-cli"}}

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

        response = result["messages"][-1]
        print(response.text)
        usage = response.usage_metadata
        if usage is not None:
            print(
                f"Tokens d'entrée : {usage['input_tokens']} | "
                f"Tokens de sortie : {usage['output_tokens']}"
            )
        else:
            print("Tokens d'entrée et de sortie : indisponibles.")
        # print(result["messages"][-1])


if __name__ == "__main__":
    asyncio.run(main())
