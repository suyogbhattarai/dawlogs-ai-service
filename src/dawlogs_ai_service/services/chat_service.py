import logging  # Records provider failures in the Docker service logs.
from collections.abc import AsyncIterator  # Types the asynchronous stream of events.
from typing import Any  # Allows event dictionaries to contain different value types.
from dawlogs_ai_service.api.schemas.chat import ChatRequest  # Imports the validated chat request model.
from dawlogs_ai_service.providers.gemini import stream_text  # Imports the Gemini text stream.
from google.genai.errors import APIError  # Identifies errors returned by Gemini's API.
from dawlogs_ai_service.prompts.chat import build_chat_system_instructions  # Imports the function that builds model instructions from DAW context.
logger = logging.getLogger(__name__)  # Creates a logger for this module.

async def stream_chat_events(  # Defines the service function that emits chat events.
    request: ChatRequest,  # Receives the prompt and the request's thread data.
) -> AsyncIterator[dict[str, Any]]:  # Declares that it asynchronously yields event dictionaries.
    # Tells the client the model-generation stage has started.
    yield {"telemetry": "Generating a response with Gemini.", "stage": "model"}

    try:  # Handles expected API and configuration errors during generation.
        history = [  # Prepares prior messages in the role format Gemini expects.
            ("user" if message.role == "user" else "model", message.content)  # Maps the DAW's "ai" role to Gemini's "model".
            for message in request.history  # Converts each earlier message in order.
        ]  # Finishes preparing the prior conversation.
        system_instruction = build_chat_system_instructions(request.project_context)

        async for text_chunk in stream_text(request.prompt, history, system_instruction):  # Streams a response using history plus the new prompt.
            yield {"chunk": text_chunk}  # Forwards each chunk to the SSE route immediately.
    except (APIError, RuntimeError):  # Handles Gemini API failures and missing-key configuration.
        logger.exception("Gemini text generation failed")  # Logs diagnostic details without sending them to the client.
        yield {"error": "Gemini generation failed. Check the service logs for details."}  # Reports a safe, visible error.
        yield {"done": True, "thread_id": request.thread_id}  # Closes the client-side stream and returns its thread ID.
        return  # Stops the generator after reporting the failure.

    yield {"done": True, "thread_id": request.thread_id}  # Marks successful generation as complete.