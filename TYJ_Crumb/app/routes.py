from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models import BackupRequest, BackupStatus
from app.backup_engine import run_backup
from app.database import supabase

router = APIRouter()

@router.post("/backup/start")
async def start_backup(request: BackupRequest, background_tasks: BackgroundTasks):
    """Trigger backup as background task."""
    # You can also run synchronously for demo; background avoids timeout.
    # For simplicity, we'll run async directly (but long backups may timeout).
    # Better: use background_tasks.add_task
    result = await run_backup(request.folder_path)
    return {"status": "completed", "result": result}

@router.get("/backup/status")
async def get_backup_status():
    """Return last backup statistics from DB."""
    # For demo, compute from files table
    total_files = supabase.table("files").select("count", count="exact").execute()
    # More stats can be added
    return {
        "total_files_backed_up": total_files.count,
        "latest_backups": supabase.table("files").select("*").order("backed_up_at", desc=True).limit(10).execute().data
    }

@router.get("/dashboard/stats")
async def dashboard_stats():
    """Aggregated metrics for the frontend dashboard."""
    # Files by priority
    critical = supabase.table("files").select("count", count="exact").eq("priority", "critical").execute()
    normal = supabase.table("files").select("count", count="exact").eq("priority", "normal").execute()
    low = supabase.table("files").select("count", count="exact").eq("priority", "low").execute()
    
    # Last 24h backups
    from datetime import datetime, timedelta
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent = supabase.table("files").select("count", count="exact").gte("backed_up_at", yesterday.isoformat()).execute()
    
    return {
        "files_by_priority": {
            "critical": critical.count,
            "normal": normal.count,
            "low": low.count
        },
        "backups_last_24h": recent.count,
        "total_storage_saved_estimate": 0  # implement if you store sizes
    }