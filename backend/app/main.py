from fastapi import FastAPI, Depends
from app.services.llm_router import registry
from app.utils.auth import verify_api_key
from app.routes import chat, upload, health, file_chat, batch_operations

app = FastAPI(title="Multi LLM Chatbot API")

# include routers
app.include_router(health.router, tags=["health"])
app.include_router(chat.router, tags=["chat"])
app.include_router(upload.router, tags=["upload"])
app.include_router(file_chat.router, tags=["file-chat"])
app.include_router(batch_operations.router, tags=["batch-operations"])

@app.get("/models", dependencies=[Depends(verify_api_key)])
def list_models():
    return {"models": registry.list()}


