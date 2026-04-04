import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Supabase
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")
    
    # Backblaze B2 (S3-compatible)
    B2_ACCESS_KEY = os.getenv("B2_ACCESS_KEY_ID")
    B2_SECRET_KEY = os.getenv("B2_SECRET_ACCESS_KEY")
    B2_ENDPOINT = os.getenv("B2_ENDPOINT_URL")
    B2_BUCKET = os.getenv("B2_BUCKET_NAME")
    
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    
    # Backup settings
    BACKUP_ROOT = os.getenv("BACKUP_ROOT_PATH", "./test_backup")
    MAX_PARALLEL = int(os.getenv("MAX_PARALLEL_UPLOADS", "5"))