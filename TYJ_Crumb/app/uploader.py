import boto3
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.config import Config

# Initialize S3 client for Backblaze B2
s3_client = boto3.client(
    "s3",
    endpoint_url=Config.B2_ENDPOINT,
    aws_access_key_id=Config.B2_ACCESS_KEY,
    aws_secret_access_key=Config.B2_SECRET_KEY,
    region_name="auto"          # B2 uses "auto" region for S3 compatibility
)

def upload_file_to_b2(local_path: str, object_key: str) -> bool:
    """Upload a single file to Backblaze B2 bucket."""
    try:
        s3_client.upload_file(local_path, Config.B2_BUCKET, object_key)
        return True
    except Exception as e:
        print(f"Upload failed for {object_key}: {e}")
        return False

def parallel_upload(files: list, max_workers: int = Config.MAX_PARALLEL) -> dict:
    """Upload multiple files in parallel. Returns {success_count, failed_list}."""
    success = 0
    failed = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_file = {
            executor.submit(upload_file_to_b2, f["full_path"], f["path"]): f
            for f in files
        }
        for future in as_completed(future_to_file):
            if future.result():
                success += 1
            else:
                failed.append(future_to_file[future]["path"])
    return {"success": success, "failed": failed}