
# The graph knows:

# Which nodes exist.
# What order they run in.
# When to use a tool.
# How to return to Gemini.


from langgraph.graph import END, START, StateGraph  # Provides graph construction and the start/end markers.
from langgraph.prebuilt import ToolNode, tools_condition  # Routes tool calls and executes the registered tool.

from dawlogs_ai_service.actions.tools import propose_add_fx  # Imports the only tool this graph currently permits.
from dawlogs_ai_service.agents.model_node import call_model  # Imports the Gemini model node.
from dawlogs_ai_service.agents.state import DawlogsAgentState  # Imports the shared graph-state type.


builder = StateGraph(DawlogsAgentState)  # Creates a graph whose nodes share DawlogsAgentState.
builder.add_node("model", call_model)  # Adds the node that asks Gemini for text or a tool call.
builder.add_node("tools", ToolNode([propose_add_fx]))  # Adds a node that can run only the FX proposal tool.

builder.add_edge(START, "model")  # Sends each new graph run to Gemini first.
builder.add_conditional_edges("model", tools_condition)  # Routes tool-call responses to tools, and ordinary answers to END.
builder.add_edge("tools", "model")  # Returns the proposal result to Gemini so it can finish its response.



graph = builder.compile()  # Compiles the connected nodes and routes into an executable LangGraph.


# Start → Gemini
#          ├─ no tool call → End
#          └─ requests propose_add_fx → ToolNode runs it → Gemini → End

