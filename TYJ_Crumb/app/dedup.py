from app.database import supabase

def is_duplicate(file_hash: str) -> bool:
    """Return True if this hash already exists in DB."""
    result = supabase.table("files").select("id").eq("hash", file_hash).execute()
    return len(result.data) > 0

def record_file(file_metadata: dict):
    """Insert or update file record after backup."""
    supabase.table("files").upsert({
        "path": file_metadata["path"],
        "hash": file_metadata["hash"],
        "last_modified": file_metadata["last_modified"],
        "priority": file_metadata["priority"],
        "backed_up_at": "now()",
        "version": file_metadata.get("version", 1)
    }, on_conflict="path").execute()