from fastapi import FastAPI 
from dawlogs_ai_service.api.routes.health import router as health_router
from dawlogs_ai_service.api.routes.chat import router as chat_router

# Create the FastAPI application that Uvicorn will serve.
app = FastAPI(title="Dawlogs AI Service", version="0.1.0")
app.include_router(health_router)
app.include_router(chat_router)
