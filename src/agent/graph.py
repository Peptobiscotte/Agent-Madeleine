from .nodes import chatbot
from .state import AgentState
from functools import partial

from langchain_core.language_models import BaseChatModel
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import InMemorySaver


def build_graph(llm: BaseChatModel):

    builder = StateGraph(AgentState)
    chatbot_node = partial(chatbot, llm=llm)

    builder.add_node("chatbot", chatbot_node)
    builder.add_edge(START, "chatbot")
    builder.add_edge("chatbot", END)

    checkpointer = InMemorySaver()

    return builder.compile(checkpointer=checkpointer)
