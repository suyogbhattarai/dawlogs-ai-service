from collections.abc import AsyncIterator  # Types the asynchronous sequence of events sent to the route.
from typing import Any  # Allows event dictionaries to contain different value types.

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage  # Creates conversation messages and identifies tool results.

from dawlogs_ai_service.agents.graph import graph  # Imports the compiled LangGraph agent.
from dawlogs_ai_service.api.schemas.chat import ChatRequest  # Imports the validated HTTP request model.


async def stream_chat_events(  # Defines the service function that runs the graph and yields client events.
    request: ChatRequest,  # Receives the prompt, prior history, thread ID, and project context.
) -> AsyncIterator[dict[str, Any]]:  # Declares that this function asynchronously yields event dictionaries.
    yield {"telemetry": "Starting DawLogs agent graph.", "stage": "agent"}  # Tells the client the graph workflow has started.

    messages = []  # Creates the LangChain message list for this graph run.
    for history_message in request.history:  # Converts each prior message from the selected conversation.
        if history_message.role == "user":  # Checks whether this prior message came from the user.
            messages.append(HumanMessage(content=history_message.content))  # Adds it with the LangChain user role.
        else:  # Handles the DAW's "ai" role.
            messages.append(AIMessage(content=history_message.content))  # Adds it with the LangChain assistant role.

    messages.append(HumanMessage(content=request.prompt))  # Adds the newly submitted prompt after the prior history.

    initial_state = {  # Prepares the starting data passed into LangGraph.
        "messages": messages,  # Gives the graph this conversation and current prompt.
        "project_context": request.project_context,  # Gives the graph the current DAW snapshot, if supplied.
        "action_proposal": None,  # Starts with no action proposal; the graph may request one through its tool.
    }  # Finishes preparing the graph input.

    async for part in graph.astream(  # Runs the graph and receives its stream of model and node events.
        initial_state,  # Supplies the conversation and DAW context to the graph.
        stream_mode=["messages", "updates"],  # Requests model text chunks and completed node updates.
        version="v2",  # Uses LangGraph's unified stream-event format.
        config={"recursion_limit": 8},  # Limits graph cycles so repeated tool requests cannot run indefinitely.
    ):  # Finishes the graph streaming call.
        if part["type"] == "messages":
            message_chunk, metadata = part["data"]

            if metadata.get("langgraph_node") == "model":
                content = message_chunk.content
                text_parts = []

                if isinstance(content, str):
                    text_parts.append(content)
                elif isinstance(content, list):
                    for block in content:
                        if isinstance(block, str):
                            text_parts.append(block)
                        elif isinstance(block, dict) and block.get("type") == "text":
                            block_text = block.get("text")
                            if isinstance(block_text, str):
                                text_parts.append(block_text)

                text = "".join(text_parts)
                if text:
                    yield {"chunk": text}

        if part["type"] == "updates":  # Handles completed graph-node results.
            tool_update = part["data"].get("tools", {})  # Gets results from the graph's tool node, if it ran.
            for tool_message in tool_update.get("messages", []):  # Examines each result returned by a tool.
                if isinstance(tool_message, ToolMessage) and isinstance(tool_message.content, str):  # Checks for a text tool result.
                    if tool_message.content.startswith("@@ACTION:"):  # Detects the frontend-compatible action proposal tag.
                        yield {"action": tool_message.content}  # Sends the proposal for the frontend to handle after approval.

    yield {"done": True, "thread_id": request.thread_id}  # Tells the client the graph run is complete and echoes the supplied thread ID.

#     React / curl
#     |
#     | POST /api/mix/chat/
#     v
# FastAPI chat route
#     |
#     v
# chat_service.py
#     |
#     v
# LangGraph graph
#     |
#     +--> model node --> Gemini
#     |       |
#     |       +--> text response
#     |       |
#     |       +--> tool request
#     |
#     +--> tools node --> propose_add_fx()
#     |
#     v
# SSE events