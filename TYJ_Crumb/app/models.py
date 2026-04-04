from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FileMetadata(BaseModel):
    path: str
    hash: str
    last_modified: float
    priority: str  # "critical", "normal", "low"
    backed_up_at: Optional[datetime] = None
    version: int = 1

class BackupRequest(BaseModel):
    folder_path: str

class BackupStatus(BaseModel):
    total_files: int
    changed_files: int
    duplicates_skipped: int
    uploaded_files: int
    storage_saved_bytes: int
    duration_seconds: float