from langchain_core.runnables import Runnable
from langchain_core.messages import SystemMessage

from .state import AgentState
from .prompts import SYSTEM_PROMPT


async def chatbot(
    state: AgentState,
    llm: Runnable
) -> dict:

    messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
    response = await llm.ainvoke(messages)

    return {"messages": [response]}
