# backend/app/routes/chat.py
import logging
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from app.schemas import ChatRequest
from app.services.llm_router import query_model
from app.utils.auth import verify_api_key

router = APIRouter()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@router.post("/chat", dependencies=[Depends(verify_api_key)])
def chat(request: ChatRequest):
    try:
        if request.stream:
            def event_gen():
                try:
                    result = query_model(request.model_id, request.messages)
                    # TODO: stream parsing; placeholder for now
                    yield f"data: {result}\n\n"
                    yield "data: [DONE]\n\n"
                except Exception as e:
                    logger.error(f"Error in streaming: {str(e)}")
                    yield f"data: Error: {str(e)}\n\n"
            return StreamingResponse(event_gen(), media_type="text/event-stream")
        else:
            result = query_model(request.model_id, request.messages)
            return JSONResponse({"content": result})
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
