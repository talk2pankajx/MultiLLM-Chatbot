"""
Batch Operations Routes
Handle batch file uploads, conversions, and ZIP operations
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from typing import List, Optional
import io
import json

from app.utils.auth import verify_api_key
from app.services.batch_processor import batch_processor, file_converter
from app.services.file_storage import file_storage

router = APIRouter()

@router.post("/batch/upload", dependencies=[Depends(verify_api_key)])
async def batch_upload_files(files: List[UploadFile] = File(...)):
    """
    Upload multiple files in batch
    """
    try:
        if len(files) > 50:  # Limit batch size
            raise HTTPException(status_code=400, detail="Too many files. Maximum 50 files per batch.")
        
        # Prepare files data
        files_data = []
        for file in files:
            content = await file.read()
            files_data.append({
                "filename": file.filename or "unknown",
                "content": content,
                "mime_type": file.content_type or "application/octet-stream"
            })
        
        # Process batch
        results = batch_processor.process_batch_upload(files_data)
        
        return {
            "status": "success",
            "message": f"Batch upload completed. {results['successful']} successful, {results['failed']} failed.",
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch upload failed: {str(e)}")

@router.post("/batch/convert", dependencies=[Depends(verify_api_key)])
async def batch_convert_files(
    file_ids: List[str],
    target_format: str = Query(..., description="Target format (pdf_to_txt, docx_to_txt, image_to_txt)")
):
    """
    Convert multiple files to a different format
    """
    try:
        if target_format not in file_converter.get_supported_conversions():
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported conversion format: {target_format}"
            )
        
        converted_files = []
        errors = []
        
        for file_id in file_ids:
            # Get file data
            file_data = file_storage.get_file(file_id)
            if not file_data:
                errors.append({"file_id": file_id, "error": "File not found"})
                continue
            
            # Convert file
            result = file_converter.convert_file(file_data, target_format)
            
            if result["status"] == "success":
                # Store converted file
                converted_file_id = file_storage.store_file(result)
                converted_files.append({
                    "original_file_id": file_id,
                    "converted_file_id": converted_file_id,
                    "filename": result["filename"],
                    "size": result["size"]
                })
            else:
                errors.append({
                    "file_id": file_id,
                    "error": result["error"]
                })
        
        return {
            "status": "success",
            "message": f"Batch conversion completed. {len(converted_files)} successful, {len(errors)} failed.",
            "converted_files": converted_files,
            "errors": errors
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch conversion failed: {str(e)}")

@router.post("/batch/zip", dependencies=[Depends(verify_api_key)])
async def create_zip_archive(file_ids: List[str]):
    """
    Create a ZIP archive from multiple files
    """
    try:
        if len(file_ids) > 100:  # Limit ZIP size
            raise HTTPException(status_code=400, detail="Too many files. Maximum 100 files per ZIP.")
        
        # Validate file IDs
        valid_files = []
        for file_id in file_ids:
            file_data = file_storage.get_file(file_id)
            if file_data:
                valid_files.append(file_data["filename"])
            else:
                raise HTTPException(status_code=404, detail=f"File {file_id} not found")
        
        # Create ZIP
        zip_content = batch_processor.create_zip_archive(file_ids)
        
        # Return ZIP file
        return StreamingResponse(
            io.BytesIO(zip_content),
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=files_archive.zip"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ZIP creation failed: {str(e)}")

@router.post("/batch/extract-zip", dependencies=[Depends(verify_api_key)])
async def extract_zip_archive(file: UploadFile = File(...)):
    """
    Extract files from a ZIP archive and upload them
    """
    try:
        if not file.filename.endswith('.zip'):
            raise HTTPException(status_code=400, detail="File must be a ZIP archive")
        
        # Read ZIP content
        zip_content = await file.read()
        
        # Extract files
        extracted_files = batch_processor.extract_zip_archive(zip_content)
        
        if len(extracted_files) > 50:  # Limit extraction size
            raise HTTPException(status_code=400, detail="Too many files in ZIP. Maximum 50 files.")
        
        # Process extracted files
        results = batch_processor.process_batch_upload(extracted_files)
        
        return {
            "status": "success",
            "message": f"ZIP extraction completed. {results['successful']} files extracted successfully.",
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ZIP extraction failed: {str(e)}")

@router.get("/batch/supported-conversions", dependencies=[Depends(verify_api_key)])
async def get_supported_conversions():
    """
    Get list of supported file conversions
    """
    try:
        conversions = file_converter.get_supported_conversions()
        return {
            "status": "success",
            "supported_conversions": conversions,
            "count": len(conversions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch/delete", dependencies=[Depends(verify_api_key)])
async def batch_delete_files(file_ids: List[str]):
    """
    Delete multiple files in batch
    """
    try:
        deleted_count = 0
        errors = []
        
        for file_id in file_ids:
            success = file_storage.delete_file(file_id)
            if success:
                deleted_count += 1
            else:
                errors.append({"file_id": file_id, "error": "File not found"})
        
        return {
            "status": "success",
            "message": f"Batch deletion completed. {deleted_count} files deleted.",
            "deleted_count": deleted_count,
            "errors": errors
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch deletion failed: {str(e)}")

@router.post("/batch/export-metadata", dependencies=[Depends(verify_api_key)])
async def export_files_metadata(file_ids: List[str]):
    """
    Export metadata for multiple files as JSON
    """
    try:
        metadata = []
        
        for file_id in file_ids:
            file_data = file_storage.get_file(file_id)
            if file_data:
                # Remove content for metadata export (keep only preview)
                metadata_item = file_data.copy()
                if "content" in metadata_item:
                    metadata_item["content_preview"] = metadata_item["content"][:500] + "..." if len(metadata_item["content"]) > 500 else metadata_item["content"]
                    del metadata_item["content"]
                metadata.append(metadata_item)
        
        # Return as JSON file
        json_content = json.dumps(metadata, indent=2)
        
        return StreamingResponse(
            io.StringIO(json_content),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=files_metadata.json"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Metadata export failed: {str(e)}")
