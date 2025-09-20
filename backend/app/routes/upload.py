# backend/app/routes/upload.py
import mimetypes
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
from app.utils.auth import verify_api_key
from app.services.file_processor import file_processor
from app.services.file_storage import file_storage
from app.models.file_models import FileUploadResponse

router = APIRouter()

@router.post("/upload", dependencies=[Depends(verify_api_key)])
async def upload_file(file: UploadFile = File(...)):
    """
    Upload and process a file for LLM inference
    """
    try:
        # Read file content
        content = await file.read()
        
        # Get MIME type
        mime_type, _ = mimetypes.guess_type(file.filename or "")
        if not mime_type:
            mime_type = file.content_type or "application/octet-stream"
        
        # Process the file
        processed_data = file_processor.process_file(
            file_content=content,
            filename=file.filename or "unknown",
            mime_type=mime_type
        )
        
        # Store file metadata
        file_id = file_storage.store_file(processed_data)
        
        # Return response
        return JSONResponse({
            "status": "success",
            "file_id": file_id,
            "filename": processed_data["filename"],
            "mime_type": processed_data["mime_type"],
            "size": processed_data["size"],
            "content_type": processed_data.get("content_type"),
            "message": "File uploaded and processed successfully"
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@router.get("/files", dependencies=[Depends(verify_api_key)])
async def list_files():
    """
    List all uploaded files
    """
    try:
        files = file_storage.list_files()
        return JSONResponse({
            "status": "success",
            "files": files,
            "count": len(files)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files/{file_id}", dependencies=[Depends(verify_api_key)])
async def get_file(file_id: str):
    """
    Get file metadata by ID
    """
    try:
        file_data = file_storage.get_file(file_id)
        if not file_data:
            raise HTTPException(status_code=404, detail="File not found")
        
        return JSONResponse({
            "status": "success",
            "file": file_data
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/files/{file_id}", dependencies=[Depends(verify_api_key)])
async def delete_file(file_id: str):
    """
    Delete a file
    """
    try:
        success = file_storage.delete_file(file_id)
        if not success:
            raise HTTPException(status_code=404, detail="File not found")
        
        return JSONResponse({
            "status": "success",
            "message": "File deleted successfully"
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files/search", dependencies=[Depends(verify_api_key)])
async def search_files(query: str = Query(..., description="Search query")):
    """
    Search files by filename or content
    """
    try:
        results = file_storage.search_files(query)
        return JSONResponse({
            "status": "success",
            "query": query,
            "results": results,
            "count": len(results)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/upload/supported-types", dependencies=[Depends(verify_api_key)])
async def get_supported_types():
    """
    Get list of supported file types
    """
    try:
        supported_types = file_processor.get_supported_types()
        return JSONResponse({
            "status": "success",
            "supported_types": supported_types,
            "count": len(supported_types)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
