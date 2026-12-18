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

    message = input("Madeleine > ")

    result = await graph.ainvoke({
        "messages": [HumanMessage(content=message)]
    })

    print(result["messages"])


if __name__ == "__main__":
    asyncio.run(main())
