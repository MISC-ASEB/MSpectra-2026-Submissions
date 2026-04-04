from supabase import create_client, Client
from app.config import Config

supabase: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)

# Ensure table exists (run once manually or via migration)
# Table schema: files (
#   id uuid primary key,
#   path text unique,
#   hash text,
#   last_modified float,
#   priority text,
#   backed_up_at timestamp,
#   version int default 1
# )