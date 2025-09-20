"""
Batch Processing Service
Handles batch file uploads and conversions
"""

import os
import asyncio
import aiofiles
from typing import List, Dict, Any, Optional
from pathlib import Path
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
import mimetypes

from .file_processor import file_processor
from .file_storage import file_storage

class BatchProcessor:
    """Handles batch file operations"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
    
    def process_batch_upload(self, files_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process multiple files in batch
        
        Args:
            files_data: List of dicts with 'content', 'filename', 'mime_type'
            
        Returns:
            Dict with batch processing results
        """
        results = {
            "total_files": len(files_data),
            "successful": 0,
            "failed": 0,
            "results": [],
            "errors": []
        }
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_file = {
                executor.submit(self._process_single_file, file_data): file_data
                for file_data in files_data
            }
            
            # Collect results
            for future in as_completed(future_to_file):
                file_data = future_to_file[future]
                try:
                    result = future.result()
                    if result["status"] == "success":
                        results["successful"] += 1
                        # Store file metadata
                        file_id = file_storage.store_file(result)
                        result["file_id"] = file_id
                    else:
                        results["failed"] += 1
                        results["errors"].append({
                            "filename": file_data["filename"],
                            "error": result["error"]
                        })
                    
                    results["results"].append(result)
                    
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append({
                        "filename": file_data["filename"],
                        "error": str(e)
                    })
        
        return results
    
    def _process_single_file(self, file_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single file"""
        return file_processor.process_file(
            file_content=file_data["content"],
            filename=file_data["filename"],
            mime_type=file_data["mime_type"]
        )
    
    def create_zip_archive(self, file_ids: List[str]) -> bytes:
        """
        Create a ZIP archive from multiple files
        
        Args:
            file_ids: List of file IDs to include in archive
            
        Returns:
            ZIP file content as bytes
        """
        zip_buffer = tempfile.NamedTemporaryFile(delete=False)
        
        try:
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                for file_id in file_ids:
                    file_data = file_storage.get_file(file_id)
                    if file_data and file_data.get("content"):
                        # Add file to ZIP
                        zip_file.writestr(
                            file_data["filename"],
                            file_data["content"]
                        )
            
            # Read ZIP content
            zip_buffer.seek(0)
            zip_content = zip_buffer.read()
            
            return zip_content
            
        finally:
            zip_buffer.close()
            os.unlink(zip_buffer.name)
    
    def extract_zip_archive(self, zip_content: bytes) -> List[Dict[str, Any]]:
        """
        Extract files from a ZIP archive
        
        Args:
            zip_content: ZIP file content as bytes
            
        Returns:
            List of extracted file data
        """
        extracted_files = []
        
        with tempfile.NamedTemporaryFile(delete=False) as temp_zip:
            temp_zip.write(zip_content)
            temp_zip.flush()
            
            try:
                with zipfile.ZipFile(temp_zip.name, 'r') as zip_file:
                    for file_info in zip_file.filelist:
                        if not file_info.is_dir():
                            # Extract file content
                            content = zip_file.read(file_info.filename)
                            
                            # Determine MIME type
                            mime_type, _ = mimetypes.guess_type(file_info.filename)
                            if not mime_type:
                                mime_type = "application/octet-stream"
                            
                            extracted_files.append({
                                "filename": file_info.filename,
                                "content": content,
                                "mime_type": mime_type,
                                "size": len(content)
                            })
                            
            finally:
                os.unlink(temp_zip.name)
        
        return extracted_files

class FileConverter:
    """Handles file format conversions"""
    
    def __init__(self):
        self.supported_conversions = {
            "pdf_to_txt": self._pdf_to_txt,
            "docx_to_txt": self._docx_to_txt,
            "image_to_txt": self._image_to_txt,
        }
    
    def convert_file(self, file_data: Dict[str, Any], target_format: str) -> Dict[str, Any]:
        """
        Convert a file to a different format
        
        Args:
            file_data: File data dict
            target_format: Target format (pdf_to_txt, docx_to_txt, image_to_txt)
            
        Returns:
            Converted file data
        """
        if target_format not in self.supported_conversions:
            return {
                "status": "error",
                "error": f"Conversion to {target_format} not supported"
            }
        
        try:
            converter = self.supported_conversions[target_format]
            converted_content = converter(file_data)
            
            return {
                "status": "success",
                "filename": f"{Path(file_data['filename']).stem}.txt",
                "mime_type": "text/plain",
                "content": converted_content,
                "size": len(converted_content),
                "original_format": file_data["mime_type"],
                "converted_format": "text/plain"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": f"Conversion failed: {str(e)}"
            }
    
    def _pdf_to_txt(self, file_data: Dict[str, Any]) -> str:
        """Convert PDF to text"""
        # Use the existing PDF processor
        result = file_processor.process_file(
            file_content=file_data["content"],
            filename=file_data["filename"],
            mime_type="application/pdf"
        )
        
        if result["status"] == "success":
            return result["content"]
        else:
            raise Exception(result["error"])
    
    def _docx_to_txt(self, file_data: Dict[str, Any]) -> str:
        """Convert DOCX to text"""
        # Use the existing DOCX processor
        result = file_processor.process_file(
            file_content=file_data["content"],
            filename=file_data["filename"],
            mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        
        if result["status"] == "success":
            return result["content"]
        else:
            raise Exception(result["error"])
    
    def _image_to_txt(self, file_data: Dict[str, Any]) -> str:
        """Convert image to text using OCR"""
        # Use the existing image processor
        result = file_processor.process_file(
            file_content=file_data["content"],
            filename=file_data["filename"],
            mime_type=file_data["mime_type"]
        )
        
        if result["status"] == "success":
            return result["content"]
        else:
            raise Exception(result["error"])
    
    def get_supported_conversions(self) -> List[str]:
        """Get list of supported conversions"""
        return list(self.supported_conversions.keys())

# Global instances
batch_processor = BatchProcessor()
file_converter = FileConverter()
