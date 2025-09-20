# backend/app/models/file_models.py
from pydantic import BaseModel

class FileUploadResponse(BaseModel):
    status: str
    file_id: str   # reference for RAG retrieval
