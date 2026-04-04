import time
import asyncio
from app.scanner import scan_directory
from app.ai_engine import get_priority_with_groq
from app.dedup import is_duplicate, record_file
from app.uploader import parallel_upload
from app.config import Config

async def run_backup(folder_path: str) -> dict:
    start_time = time.time()
    
    # 1. Scan & detect changes
    changed_files = scan_directory(folder_path)
    total_changed = len(changed_files)
    
    # 2. AI prioritization & dedup filtering
    prioritized_files = []
    duplicates_skipped = 0
    for f in changed_files:
        # Dedup check
        if is_duplicate(f["hash"]):
            duplicates_skipped += 1
            continue
        # Get priority
        priority = get_priority_with_groq(f["path"])
        f["priority"] = priority
        prioritized_files.append(f)
    
    # 3. Sort by priority (critical first)
    priority_order = {"critical": 0, "normal": 1, "low": 2}
    prioritized_files.sort(key=lambda x: priority_order[x["priority"]])
    
    # 4. Upload in parallel
    upload_result = parallel_upload(prioritized_files)
    
    # 5. Record metadata in DB for successfully uploaded files
    uploaded_metadata = []
    for f in prioritized_files:
        if f["path"] not in upload_result["failed"]:
            record_file({
                "path": f["path"],
                "hash": f["hash"],
                "last_modified": f["last_modified"],
                "priority": f["priority"]
            })
            uploaded_metadata.append(f)
    
    # 6. Calculate storage saved (dedup)
    # We approximate: each duplicate would have been same size as original.
    # For simplicity, we use file sizes; but we don't track size here.
    # In production, store file_size in DB.
    storage_saved_bytes = 0  # can be enhanced
    
    duration = time.time() - start_time
    
    return {
        "total_files_scanned": total_changed,
        "duplicates_skipped": duplicates_skipped,
        "uploaded_files": upload_result["success"],
        "failed_files": upload_result["failed"],
        "storage_saved_bytes": storage_saved_bytes,
        "duration_seconds": duration
    }