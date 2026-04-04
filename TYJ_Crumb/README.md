Team Name: TYJ\_Crumbs
Team Members:
C Jishnu Sai (BL.SC.U4CSE24107)

Yaswanth G (BL.SC.U4CSE24116)

Tarun T R (BL.SC.U4CSE24123)



Problem Statement (Microsoft):


How can we design an AI-powered backup system that reduces backup

time by efficiently detecting changes, eliminating redundancy, and

optimizing data transfer?



\- Design a system which optimizes backup processes  

\- Detect changes in files using hashing techniques  

\- Perform incremental backups instead of full backups  

\- Eliminate duplicate data using deduplication techniques  

\- Upload data in parallel to improve speed  

\- Prioritize critical data using AI-based decision making  

\- Minimize backup time and storage usage  

\- Key feature: fast, efficient, and resource-optimized backups



\## 🛠️ Tech Stack



\### Backend

\- \*\*Python 3.13\*\* – Core programming language

\- \*\*FastAPI\*\* – REST API framework for async endpoints

\- \*\*Uvicorn\*\* – ASGI server for running FastAPI



\### AI \& Prioritization

\- \*\*Groq API\*\* – Ultra‑fast inference using `llama-3.3-70b-versatile` for file priority classification (critical/normal/low)

\- \*\*Fallback rule‑based logic\*\* – Ensures system works even if API limits are reached



\### Cloud Storage

\- \*\*Backblaze B2\*\* – S3‑compatible object storage (10 GB free tier, zero egress fees)

\- \*\*boto3\*\* – Python SDK for S3/B2 uploads



\### Database \& Metadata

\- \*\*Supabase\*\* – PostgreSQL backend for storing file hashes, priorities, and backup history

\- \*\*Supabase Python Client\*\* – Real‑time sync and easy CRUD operations



\### Parallel Uploads

\- \*\*Python `concurrent.futures.ThreadPoolExecutor`\*\* – Multi‑threaded parallel file uploads



\### File Processing

\- \*\*hashlib (SHA‑256)\*\* – Change detection and deduplication via file hashing

\- \*\*os \& aiofiles\*\* – File system scanning and async I/O



\### Environment \& Config

\- \*\*python-dotenv\*\* – Manage environment variables (API keys, endpoints)



\### Deployment (Planned)

\- \*\*Frontend\*\*: Custom TKinter

\- \*\*Backend API\*\*: FastAPI

