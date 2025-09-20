"""
File Storage Service
Manages uploaded files and their metadata
"""

import os
import json
import uuid
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime

class FileStorage:
    """Manages file storage and metadata"""
    
    def __init__(self, storage_dir: str = "uploads"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        # In-memory storage for file metadata (in production, use a database)
        self.file_metadata: Dict[str, Dict[str, Any]] = {}
        self._load_metadata()
    
    def store_file(self, file_data: Dict[str, Any]) -> str:
        """
        Store file metadata
        
        Args:
            file_data: Processed file data from FileProcessor
            
        Returns:
            file_id: Unique identifier for the stored file
        """
        file_id = file_data["file_id"]
        
        # Add timestamp
        file_data["uploaded_at"] = datetime.now().isoformat()
        
        # Store metadata
        self.file_metadata[file_id] = file_data
        
        # Save metadata to disk
        self._save_metadata()
        
        return file_id
    
    def get_file(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get file metadata by ID"""
        return self.file_metadata.get(file_id)
    
    def list_files(self) -> List[Dict[str, Any]]:
        """List all stored files"""
        return list(self.file_metadata.values())
    
    def delete_file(self, file_id: str) -> bool:
        """Delete file metadata"""
        if file_id in self.file_metadata:
            del self.file_metadata[file_id]
            self._save_metadata()
            return True
        return False
    
    def search_files(self, query: str) -> List[Dict[str, Any]]:
        """Search files by filename or content"""
        query_lower = query.lower()
        results = []
        
        for file_data in self.file_metadata.values():
            # Search in filename
            if query_lower in file_data.get("filename", "").lower():
                results.append(file_data)
                continue
            
            # Search in content (first 1000 characters)
            content = file_data.get("content", "")
            if content and query_lower in content.lower()[:1000]:
                results.append(file_data)
        
        return results
    
    def _save_metadata(self):
        """Save metadata to disk"""
        metadata_file = self.storage_dir / "metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(self.file_metadata, f, indent=2)
    
    def _load_metadata(self):
        """Load metadata from disk"""
        metadata_file = self.storage_dir / "metadata.json"
        if metadata_file.exists():
            try:
                with open(metadata_file, 'r') as f:
                    self.file_metadata = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.file_metadata = {}

# Global file storage instance
file_storage = FileStorage()
