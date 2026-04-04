from __future__ import annotations

import shutil
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from voice_agent.app import VoiceAgentApplication

app = FastAPI(title="Hackathon Voice Agent", version="0.1.0")
voice_app = VoiceAgentApplication()
web_dir = Path(__file__).resolve().parent / "web"

cors_origins = [
    origin.strip()
    for origin in voice_app.settings.cors_origins.split(",")
    if origin.strip()
]
allow_all_origins = "*" in cors_origins or not cors_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all_origins else cors_origins,
    allow_credentials=not allow_all_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/generated-audio", StaticFiles(directory=voice_app.settings.output_dir), name="generated-audio")
app.mount("/web", StaticFiles(directory=web_dir), name="web")


class StartSessionRequest(BaseModel):
    caller_phone: str | None = None
    synthesize: bool = True


class TurnRequest(BaseModel):
    text: str
    synthesize: bool = True


def serialize_response(request: Request, response) -> dict:
    payload = asdict(response)
    if response.audio_path:
        filename = Path(response.audio_path).name
        payload["audio_url"] = str(request.url_for("generated-audio", path=filename))
    else:
        payload["audio_url"] = None
    return payload


@app.get("/", include_in_schema=False)
def customer_care_page() -> FileResponse:
    return FileResponse(web_dir / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/sessions/start")
def start_session(request: Request, body: StartSessionRequest) -> dict:
    response = voice_app.start_session(
        caller_phone=body.caller_phone,
        synthesize=body.synthesize,
    )
    return serialize_response(request, response)


@app.post("/sessions/{session_id}/turn")
def handle_turn(session_id: str, request: Request, body: TurnRequest) -> dict:
    try:
        response = voice_app.handle_text(
            session_id=session_id,
            text=body.text,
            synthesize=body.synthesize,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return serialize_response(request, response)


@app.post("/sessions/{session_id}/audio-turn")
def handle_audio_turn(
    session_id: str,
    request: Request,
    file: UploadFile = File(...),
    synthesize: bool = Form(True),
) -> dict:
    suffix = Path(file.filename or "upload.wav").suffix or ".wav"
    with NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        shutil.copyfileobj(file.file, temp)
        temp_path = Path(temp.name)
    if temp_path.stat().st_size == 0:
        temp_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="Uploaded audio was empty.")

    try:
        response = voice_app.handle_audio(
            session_id=session_id,
            audio_path=temp_path,
            synthesize=synthesize,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Audio processing failed: {exc}",
        ) from exc
    finally:
        temp_path.unlink(missing_ok=True)

    return serialize_response(request, response)
