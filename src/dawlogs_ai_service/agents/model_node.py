import os  # Reads the Gemini model name from the container environment.

from langchain_core.messages import AnyMessage, SystemMessage  # Represents graph messages and model instructions.
from langchain_google_genai import ChatGoogleGenerativeAI  # Connects LangChain to Gemini.

from dawlogs_ai_service.actions.schemas import FxSlug  # Provides the authoritative list of supported FX.
from dawlogs_ai_service.actions.tools import propose_add_fx  # Imports the proposal tool Gemini may request.
from dawlogs_ai_service.agents.state import DawlogsAgentState  # Imports the graph's shared state type.
from dawlogs_ai_service.prompts.chat import build_chat_system_instructions  # Builds instructions using DAW project context.


model = ChatGoogleGenerativeAI(  # Configures Gemini for this service.
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),  # Uses the configured model or the existing default.
    temperature=0,  # Makes responses and tool selection more consistent.
)  # Finishes configuring the model.

model_with_tools = model.bind_tools([propose_add_fx])  # Lets Gemini request a proposal when appropriate.


async def call_model(state: DawlogsAgentState) -> dict[str, list[AnyMessage]]:  # Runs Gemini and returns its response to the graph.
    supported_fx = ", ".join(FxSlug.__args__)  # Gets the supported effect slugs from the schema.

    tool_policy = (  # Explains how Gemini should interpret music-production requests.
        f"The supported effect slugs are: {supported_fx}. Treat this as the complete supported list. "  # Prevents claiming unsupported effects are available.
        "Users may describe the sound they want instead of naming a plugin. Use your audio-production knowledge "  # Allows natural-language requests.
        "to recommend a suitable supported effect when their goal is clear. For example, adding space or roominess "  # Gives a useful semantic example.
        "can reasonably be proposed as reverb; explain that interpretation in your response. "  # Makes the recommendation transparent.
        "If the user explicitly asks for an unknown or unsupported effect, do not substitute a different effect "  # Prevents the earlier unknown-effect mismatch.
        "and do not call the tool; explain the supported choices and ask what they want instead. "  # Requires clarification for unsupported requests.
        "If the user's goal is too ambiguous to choose an effect confidently, ask a clarifying question and do not call the tool. "  # Avoids guessing when intent is unclear.
        "A tool call only creates a proposal; it does not apply anything to the DAW. Never claim an effect was applied."  # Prevents false claims about execution.
    )  # Finishes the tool-use policy.

    system_instructions = (  # Combines app instructions with the effect-selection policy.
        f"{build_chat_system_instructions(state.get('project_context'))}\n\n{tool_policy}"  # Includes current project context and tool guidance.
    )  # Finishes the complete system instructions.

    response = await model_with_tools.ainvoke(  # Sends the conversation to Gemini with the proposal tool available.
        [SystemMessage(content=system_instructions), *state["messages"]]  # Places system guidance before conversation messages.
    )  # Waits for Gemini's text response or structured tool request.

    return {"messages": [response]}  # Gives the response to LangGraph, which routes tool calls to its ToolNode.