import os  # Reads the API key and model name supplied to the container.
from collections.abc import AsyncIterator, Sequence 
from google.genai import types  # Types the stream of generated text chunks.
from google import genai  # Imports Google's Gen AI SDK.

async def stream_text(prompt: str, history: Sequence[tuple[str, str]], system_instruction: str) -> AsyncIterator[str]:  # Streams generated text for one prompt.
    api_key = os.getenv("GEMINI_API_KEY")  # Reads the key from the container environment.
    if not api_key:  # Checks that the required secret is configured.
        raise RuntimeError("GEMINI_API_KEY is not set")  # Reports the missing setting without revealing a key.

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")  # Reads the configured model or uses the project default.
    client = genai.Client(api_key=api_key)  # Creates the SDK client without hardcoding the secret.


    contents = [  # Starts building the conversation in Gemini's content format.
        types.Content(role=role, parts=[types.Part.from_text(text=text)])  # Converts each prior turn into SDK content.
        for role, text in history  # Goes through the selected thread's prior messages in order.
    ]  # Finishes the list of prior conversation turns.

    contents.append(  # Adds the current prompt after the previous turns.
        types.Content(role="user", parts=[types.Part.from_text(text=prompt)])  # Marks the new prompt as a user message.
    )  # Finishes adding the current prompt.
    
    async with client.aio as async_client:  # Opens and closes the SDK's asynchronous client safely.
        chunks = await async_client.models.generate_content_stream(  # Starts Gemini's asynchronous streaming request.
            model=model,  # Selects which Gemini model to call.
            contents=contents, # Sends the conversation and current prompt together.
            config=types.GenerateContentConfig(system_instruction=system_instruction),  # Sends the assistant instruction and project context.
        )
        async for chunk in chunks:  # Receives model output incrementally as chunks arrive.
            if chunk.text:  # Skips chunks that do not contain text.
                yield chunk.text  # Passes each text chunk to the caller as soon as it is available.