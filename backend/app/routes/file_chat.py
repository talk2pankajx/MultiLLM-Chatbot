"""
File Chat Routes
Handle chat interactions with uploaded files
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
from pydantic import BaseModel
from app.utils.auth import verify_api_key
from app.services.file_storage import file_storage
from app.services.llm_router import query_model
from langchain_core.messages import HumanMessage, SystemMessage

router = APIRouter()

class FileChatRequest(BaseModel):
    model_id: str
    file_ids: List[str]
    message: str
    stream: bool = False
    include_file_content: bool = True

class FileChatResponse(BaseModel):
    model_id: str
    file_ids: List[str]
    response: str
    file_summaries: List[dict]

@router.post("/chat/with-files", dependencies=[Depends(verify_api_key)])
async def chat_with_files(request: FileChatRequest):
    """
    Chat with LLM using uploaded files as context
    """
    try:
        # Validate file IDs
        files_data = []
        for file_id in request.file_ids:
            file_data = file_storage.get_file(file_id)
            if not file_data:
                raise HTTPException(status_code=404, detail=f"File {file_id} not found")
            files_data.append(file_data)
        
        # Prepare messages with file content
        messages = []
        
        # Add system message with file context
        if request.include_file_content:
            system_content = "You are an AI assistant that can analyze and answer questions about uploaded files. "
            system_content += "The user has uploaded the following files:\n\n"
            
            for file_data in files_data:
                system_content += f"File: {file_data['filename']}\n"
                system_content += f"Type: {file_data['mime_type']}\n"
                system_content += f"Size: {file_data['size']} bytes\n"
                system_content += f"Content:\n{file_data['content'][:2000]}...\n\n"
            
            system_content += "Please answer the user's question based on the file content provided above."
            messages.append(SystemMessage(content=system_content))
        
        # Add user message
        user_content = request.message
        if not request.include_file_content:
            # If not including file content, just mention the files
            file_names = [f["filename"] for f in files_data]
            user_content = f"Files: {', '.join(file_names)}\n\nQuestion: {request.message}"
        
        messages.append(HumanMessage(content=user_content))
        
        # Get LLM response
        response_content = query_model(request.model_id, messages)
        
        # Prepare file summaries
        file_summaries = []
        for file_data in files_data:
            file_summaries.append({
                "file_id": file_data["file_id"],
                "filename": file_data["filename"],
                "mime_type": file_data["mime_type"],
                "size": file_data["size"],
                "content_preview": file_data["content"][:200] + "..." if len(file_data["content"]) > 200 else file_data["content"]
            })
        
        return JSONResponse({
            "status": "success",
            "model_id": request.model_id,
            "file_ids": request.file_ids,
            "response": response_content,
            "file_summaries": file_summaries,
            "message": "Chat completed successfully"
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat with files failed: {str(e)}")

@router.post("/chat/summarize-file", dependencies=[Depends(verify_api_key)])
async def summarize_file(
    file_id: str = Query(..., description="File ID to summarize"),
    model_id: str = Query(..., description="Model to use for summarization")
):
    """
    Generate a summary of an uploaded file
    """
    try:
        # Get file data
        file_data = file_storage.get_file(file_id)
        if not file_data:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Prepare messages for summarization
        messages = [
            SystemMessage(content="You are an AI assistant that creates concise summaries of documents. Please provide a clear, structured summary of the content."),
            HumanMessage(content=f"Please summarize the following {file_data['mime_type']} file:\n\n{file_data['content']}")
        ]
        
        # Get LLM response
        summary = query_model(model_id, messages)
        
        return JSONResponse({
            "status": "success",
            "file_id": file_id,
            "filename": file_data["filename"],
            "mime_type": file_data["mime_type"],
            "summary": summary,
            "original_size": file_data["size"],
            "content_length": len(file_data["content"])
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File summarization failed: {str(e)}")

@router.post("/chat/extract-info", dependencies=[Depends(verify_api_key)])
async def extract_info_from_file(
    file_id: str = Query(..., description="File ID to extract info from"),
    model_id: str = Query(..., description="Model to use for extraction"),
    info_type: str = Query(..., description="Type of information to extract (e.g., 'key_points', 'dates', 'names', 'custom')"),
    custom_prompt: Optional[str] = Query(None, description="Custom extraction prompt")
):
    """
    Extract specific information from an uploaded file
    """
    try:
        # Get file data
        file_data = file_storage.get_file(file_id)
        if not file_data:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Prepare extraction prompt
        if info_type == "custom" and custom_prompt:
            extraction_prompt = custom_prompt
        else:
            extraction_prompts = {
                "key_points": "Extract the key points and main ideas from this document.",
                "dates": "Extract all dates, deadlines, and time-related information from this document.",
                "names": "Extract all person names, company names, and organization names from this document.",
                "numbers": "Extract all numerical data, statistics, and quantitative information from this document.",
                "contact_info": "Extract all contact information including emails, phone numbers, and addresses.",
                "action_items": "Extract all action items, tasks, and things that need to be done from this document."
            }
            extraction_prompt = extraction_prompts.get(info_type, f"Extract {info_type} from this document.")
        
        # Prepare messages
        messages = [
            SystemMessage(content="You are an AI assistant that extracts specific information from documents. Please provide a clear, organized list of the requested information."),
            HumanMessage(content=f"{extraction_prompt}\n\nDocument content:\n{file_data['content']}")
        ]
        
        # Get LLM response
        extracted_info = query_model(model_id, messages)
        
        return JSONResponse({
            "status": "success",
            "file_id": file_id,
            "filename": file_data["filename"],
            "info_type": info_type,
            "extracted_info": extracted_info,
            "extraction_prompt": extraction_prompt
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Information extraction failed: {str(e)}")
