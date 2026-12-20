import json  # Converts each event dictionary into JSON text.
from collections.abc import AsyncIterator  # Types the stream of response strings.
from fastapi import APIRouter  # Creates a group of related API routes.
from fastapi.responses import StreamingResponse  # Sends the response progressively as a stream.
from dawlogs_ai_service.api.schemas.chat import ChatRequest  # Imports the validated request model.
from dawlogs_ai_service.services.chat_service import stream_chat_events  # Imports the chat workflow.

router = APIRouter(prefix="/api/mix", tags=["chat"])  # Groups this route under /api/mix in the API docs.

async def event_stream(request: ChatRequest) -> AsyncIterator[str]:  # Adapts service events to SSE text.
    async for event in stream_chat_events(request):  # Gets each event from the chat service as it is produced.
        encoded_event = json.dumps(event)  # Serializes the event so it can travel over HTTP.
        yield f"data: {encoded_event}\n\n"  # Sends one SSE data event; the blank line marks its end.


@router.post("/chat/")  # Exposes the same POST path as the current Django chat endpoint.
async def chat(request: ChatRequest) -> StreamingResponse:  # Validates the body and returns a stream.
    return StreamingResponse(  # Keeps this HTTP response open while events are being yielded.
        event_stream(request),  # Uses the adapter to produce the SSE response body.
        media_type="text/event-stream",  # Identifies the response as a server-sent event stream.
        headers={  # Sets headers that help prevent buffering and caching of streamed events.
            "Cache-Control": "no-cache",  # Tells clients and intermediaries not to cache the stream.
            "X-Accel-Buffering": "no",  # Asks Nginx not to buffer events before forwarding them.
        },
    )