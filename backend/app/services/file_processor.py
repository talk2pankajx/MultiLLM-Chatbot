"""
File Processing Service
Handles different file types and extracts content for LLM processing
"""

import os
import uuid
import tempfile
from typing import Dict, Any, Optional, List
from pathlib import Path
import mimetypes
import base64

# File processing libraries
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

class FileProcessor:
    """Processes different file types and extracts content"""
    
    def __init__(self):
        self.supported_types = {
            'text/plain': self._process_text,
            'text/csv': self._process_text,
            'application/pdf': self._process_pdf,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': self._process_docx,
            'image/jpeg': self._process_image,
            'image/png': self._process_image,
            'image/gif': self._process_image,
            'image/webp': self._process_image,
        }
    
    def process_file(self, file_content: bytes, filename: str, mime_type: str) -> Dict[str, Any]:
        """
        Process a file and extract content
        
        Args:
            file_content: Raw file content
            filename: Original filename
            mime_type: MIME type of the file
            
        Returns:
            Dict with processed content and metadata
        """
        file_id = str(uuid.uuid4())
        
        # Get file size
        file_size = len(file_content)
        
        # Check if file type is supported
        if mime_type not in self.supported_types:
            return {
                "file_id": file_id,
                "filename": filename,
                "mime_type": mime_type,
                "size": file_size,
                "status": "unsupported",
                "error": f"File type {mime_type} is not supported",
                "content": None
            }
        
        try:
            # Process the file
            processor = self.supported_types[mime_type]
            content = processor(file_content, filename)
            
            return {
                "file_id": file_id,
                "filename": filename,
                "mime_type": mime_type,
                "size": file_size,
                "status": "success",
                "content": content,
                "content_type": "text" if isinstance(content, str) else "image"
            }
            
        except Exception as e:
            return {
                "file_id": file_id,
                "filename": filename,
                "mime_type": mime_type,
                "size": file_size,
                "status": "error",
                "error": str(e),
                "content": None
            }
    
    def _process_text(self, content: bytes, filename: str) -> str:
        """Process text files"""
        try:
            # Try UTF-8 first
            return content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                # Try latin-1 as fallback
                return content.decode('latin-1')
            except UnicodeDecodeError:
                # If all else fails, use error replacement
                return content.decode('utf-8', errors='replace')
    
    def _process_pdf(self, content: bytes, filename: str) -> str:
        """Process PDF files"""
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 is required for PDF processing. Install with: pip install PyPDF2")
        
        text_content = []
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_file.write(content)
            temp_file.flush()
            
            try:
                with open(temp_file.name, 'rb') as pdf_file:
                    pdf_reader = PyPDF2.PdfReader(pdf_file)
                    
                    for page_num, page in enumerate(pdf_reader.pages):
                        try:
                            page_text = page.extract_text()
                            if page_text.strip():
                                text_content.append(f"--- Page {page_num + 1} ---\n{page_text}")
                        except Exception as e:
                            text_content.append(f"--- Page {page_num + 1} (Error: {e}) ---\n")
                
                return "\n\n".join(text_content)
                
            finally:
                # Clean up temp file
                os.unlink(temp_file.name)
    
    def _process_docx(self, content: bytes, filename: str) -> str:
        """Process DOCX files"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx is required for DOCX processing. Install with: pip install python-docx")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as temp_file:
            temp_file.write(content)
            temp_file.flush()
            
            try:
                doc = Document(temp_file.name)
                paragraphs = []
                
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        paragraphs.append(paragraph.text)
                
                return "\n".join(paragraphs)
                
            finally:
                # Clean up temp file
                os.unlink(temp_file.name)
    
    def _process_image(self, content: bytes, filename: str) -> str:
        """Process image files using OCR"""
        if not OCR_AVAILABLE:
            raise ImportError("PIL and pytesseract are required for image processing. Install with: pip install Pillow pytesseract")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as temp_file:
            temp_file.write(content)
            temp_file.flush()
            
            try:
                # Open image and extract text using OCR
                image = Image.open(temp_file.name)
                text = pytesseract.image_to_string(image)
                
                return text.strip()
                
            finally:
                # Clean up temp file
                os.unlink(temp_file.name)
    
    def get_supported_types(self) -> List[str]:
        """Get list of supported MIME types"""
        return list(self.supported_types.keys())
    
    def is_supported(self, mime_type: str) -> bool:
        """Check if a MIME type is supported"""
        return mime_type in self.supported_types

# Global file processor instance
file_processor = FileProcessor()
