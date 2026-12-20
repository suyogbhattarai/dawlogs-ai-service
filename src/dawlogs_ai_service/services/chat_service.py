from collections.abc import AsyncIterator  # Types the asynchronous stream of events.
from typing import Any  # Allows event dictionaries to contain different value types.
from dawlogs_ai_service.api.schemas.chat import ChatRequest  # Imports the validated chat request model.

async def stream_chat_events(  # Defines the service function that will produce chat events.
    request: ChatRequest,  # Receives the validated prompt, thread ID, history, and project context.
) -> AsyncIterator[dict[str, Any]]:  # Declares that this function asynchronously yields event dictionaries.
    # This temporary event confirms the request arrived; it is not AI-generated reasoning.
    yield {"telemetry": "Request received; AI provider is not connected yet.", "stage": "received"}
    # This placeholder lets us test streaming before connecting a model.
    yield {"chunk": "FastAPI chat streaming is connected. AI generation will be added next."}
    # Signals the stream is finished and echoes the thread ID supplied with the request.
    yield {"done": True, "thread_id": request.thread_id}