from langchain_core.language_models import BaseChatModel
from .state import AgentState


async def chatbot(
    state: AgentState,
    llm: BaseChatModel
) -> dict:

    messages = state["messages"]
    response = await llm.ainvoke(messages)

    return {"messages": [response]}
