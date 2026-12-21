from functools import partial

from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph import START, StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition

from .nodes import chatbot
from .state import AgentState


def build_graph(llm: BaseChatModel, tools: list[BaseTool]):

    builder = StateGraph(AgentState)
    llm_with_tools = llm.bind_tools(tools)
    chatbot_node = partial(chatbot, llm=llm_with_tools)

    builder.add_node("chatbot", chatbot_node)
    builder.add_node("tools", ToolNode(tools))

    builder.add_edge(START, "chatbot")
    builder.add_conditional_edges("chatbot", tools_condition)
    builder.add_edge("tools", "chatbot")

    checkpointer = InMemorySaver()

    return builder.compile(checkpointer=checkpointer)
