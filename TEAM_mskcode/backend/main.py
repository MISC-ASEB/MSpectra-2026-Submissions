# backend/main.py — new file, copy exactly
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import shutil, uuid, os
from pipeline import run_pipeline   # ← imports from pipeline.py above

app = FastAPI()
app.add_middleware(CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"])

os.makedirs("/tmp/uploads", exist_ok=True)
os.makedirs("/tmp/outputs", exist_ok=True)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/process")
async def process_video(file: UploadFile = File(...)):
    job_id      = str(uuid.uuid4())
    input_path  = f"/tmp/uploads/{job_id}.mp4"
    output_path = f"/tmp/outputs/{job_id}_out.mp4"

    with open(input_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        run_pipeline(input_path, output_path)   # ← calls your Colab logic
    except Exception as e:
        raise HTTPException(500, str(e))
    finally:
        os.remove(input_path)

    return FileResponse(output_path, media_type="video/mp4",
                        filename="tracked_output.mp4")