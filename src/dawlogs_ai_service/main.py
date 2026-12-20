from fastapi import FastAPI 

# Create the FastAPI application that Uvicorn will serve.
app = FastAPI(title="Dawlogs AI Service", version="0.1.0")

# A simple health endpoint lets us verify the service is responding.
@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}