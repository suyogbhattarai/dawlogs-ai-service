import json #serializes project context so it can be included clearly in the model instructions
from typing import Any # Allows the project context to contain difeerent JSON_compatible value types 

def build_chat_system_instructions( # Creates the system instructions for the Gemini model based on the project context.
    project_context: dict[str, Any] | None,  # Accepts the project context dictionary, which may be None if not provided.
) -> str:# Returns the complete instruction text for the model.
    instruction = (
        "You are DawLogs, an assistant for a digital audio workstation. "  # Defines the assistant's role.
        "Help the user understand and work on their music project. "  # Describes the assistant's purpose.
        "Use only facts supplied in the conversation or project context. "  # Reduces unsupported assumptions.
        "Do not claim to change the DAW; action execution is not connected yet."  # Prevents false claims during this prototype stage
    ) # Finishes the base instruction.

    if project_context:  # Adds project details only when the request actually includes them.
        instruction += "\n\nCurrent DAW project context (JSON):\n"  # Labels the following data for the model.
        instruction += json.dumps(project_context, ensure_ascii=False, indent=2)  # Formats context while preserving non-ASCII text.
        
    return instruction  # Returns the complete instruction text for the model.