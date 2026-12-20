from typing import Any  # Provides a flexible type for values inside the project context and chat history.
from pydantic import BaseModel, Field  # Provides request-model validation and safe default values. 


class ChatRequest(BaseModel):  # Defines and validates the data accepted by the chat endpoint.
    prompt: str = ""  # Holds the user's message; defaults to an empty string if omitted.
    history: list[dict[str, Any]] = Field(default_factory=list)  # Holds prior chat messages; creates a fresh list for each request.
    project_context: dict[str, Any] | None = Field(default=None, alias="projectContext")  # Accepts the browser's projectContext field and exposes it internally as project_context.
    project_id: int | str | None = None  # Holds the project identifier, which may arrive as a number or string.
    thread_id: int | str | None = None  # Holds the chat thread identifier, which may arrive as a number or string.
    system_triggered: bool = False  # Indicates whether the message was triggered by the system rather than directly by the user.