import os  # Reads the Gemini model name from the container environment.
from typing import Any  # Types the dictionary returned to LangGraph.

from langchain_core.messages import AnyMessage, SystemMessage  # Represents graph messages and the system instruction.
from langchain_google_genai import ChatGoogleGenerativeAI  # Connects LangChain to Gemini.

from dawlogs_ai_service.actions.tools import propose_add_fx  # Imports the FX proposal tool Gemini may request.
from dawlogs_ai_service.agents.state import DawlogsAgentState  # Imports the graph's shared state type.
from dawlogs_ai_service.prompts.chat import build_chat_system_instructions  # Builds instructions using DAW project context.


model = ChatGoogleGenerativeAI(  # Configures the Gemini chat model for this service.
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),  # Uses the configured model or the existing default.
    temperature=0,  # Makes tool selection and responses more consistent.
)  # Finishes the model configuration.

model_with_tools = model.bind_tools([propose_add_fx])  # Gives Gemini the tool definition; it does not execute the tool here.


async def call_model(state: DawlogsAgentState) -> dict[str, list[AnyMessage]]:  # Defines the graph node that asks Gemini what to do.
    system_message = SystemMessage(  # Creates the instruction message for this model call.
        content=build_chat_system_instructions(state.get("project_context"))  # Adds the current DAW context to the instructions.
    )  # Finishes creating the system message.

    response = await model_with_tools.ainvoke(  # Asks Gemini for a response or a structured tool-call request.
        [system_message, *state["messages"]]  # Sends instructions followed by the conversation messages.
    )  # Waits for Gemini's response.

    return {"messages": [response]}  # Adds Gemini's response to graph state; it may contain a tool call.

