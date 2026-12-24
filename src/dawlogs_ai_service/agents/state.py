from typing import Annotated, Any, TypedDict  # Provides types for graph state and its message list.
from langchain_core.messages import AnyMessage  # Represents a LangChain message from a user, AI, or tool.
from langgraph.graph.message import add_messages  # Tells LangGraph to append new messages to existing state.

class DawlogsAgentState(TypedDict):  # Defines the data the Dawlogs graph carries between its steps.
    messages: Annotated[list[AnyMessage], add_messages]  # Stores conversation messages and merges new ones into the list.
    project_context: dict[str, Any] | None  # Carries the current DAW snapshot, if the request supplied one.
    action_proposal: dict[str, Any] | None  # Holds a validated action proposal, or None when there is no action.
