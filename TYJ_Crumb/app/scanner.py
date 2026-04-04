import os
import hashlib
from typing import List, Dict
from app.database import supabase

def compute_file_hash(filepath: str) -> str:
    """SHA-256 hash of file content."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def get_previous_hash(filepath: str) -> str | None:
    """Retrieve last known hash from Supabase."""
    result = supabase.table("files").select("hash").eq("path", filepath).execute()
    if result.data:
        return result.data[0]["hash"]
    return None

def scan_directory(root_path: str) -> List[Dict]:
    """Walk directory, compute hash, compare with DB -> detect changes."""
    changed_files = []
    for dirpath, _, filenames in os.walk(root_path):
        for filename in filenames:
            full_path = os.path.join(dirpath, filename)
            rel_path = os.path.relpath(full_path, root_path)
            try:
                current_hash = compute_file_hash(full_path)
                mod_time = os.path.getmtime(full_path)
                prev_hash = get_previous_hash(rel_path)
                
                if prev_hash != current_hash:
                    changed_files.append({
                        "path": rel_path,
                        "full_path": full_path,
                        "hash": current_hash,
                        "last_modified": mod_time,
                        "changed": True
                    })
                else:
                    # No change → incremental backup skip
                    pass
            except Exception as e:
                print(f"Error scanning {full_path}: {e}")
    return changed_files