#!/usr/bin/env python
"""
Recorded-audio AGI integration for the hackathon voice agent.

Flow:
1. Start a session in the local FastAPI service.
2. Play the agent greeting audio.
3. Record a caller utterance with Asterisk.
4. Upload the WAV file to /audio-turn.
5. Download the generated audio response and play it back.
6. Repeat until the voice agent ends or escalates.

Environment variables:
- VOICE_AGENT_API_BASE
- VOICE_AGENT_TMP_DIR
- VOICE_AGENT_RECORD_TIMEOUT_MS
- VOICE_AGENT_SILENCE_SECONDS
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path
from uuid import uuid4

import requests


TMP_DIR = Path(os.getenv("VOICE_AGENT_TMP_DIR", tempfile.gettempdir()))
RECORD_TIMEOUT_MS = int(os.getenv("VOICE_AGENT_RECORD_TIMEOUT_MS", "30000"))
SILENCE_SECONDS = int(os.getenv("VOICE_AGENT_SILENCE_SECONDS", "2"))


def read_agi_env() -> dict[str, str]:
    env: dict[str, str] = {}
    while True:
        line = sys.stdin.readline().strip()
        if not line:
            break
        if ":" in line:
            key, value = line.split(":", 1)
            env[key.strip()] = value.strip()
    return env


def agi_command(command: str) -> str:
    sys.stdout.write(f"{command}\n")
    sys.stdout.flush()
    return sys.stdin.readline().strip()


def verbose(message: str, level: int = 1) -> None:
    safe = message.replace('"', "'")
    agi_command(f'VERBOSE "{safe}" {level}')


def post_json(api_base: str, path: str, payload: dict) -> dict:
    response = requests.post(f"{api_base}{path}", json=payload, timeout=60)
    response.raise_for_status()
    return response.json()


def post_audio(api_base: str, path: str, audio_file: Path, synthesize: bool = True) -> dict:
    with audio_file.open("rb") as handle:
        response = requests.post(
            f"{api_base}{path}",
            files={"file": (audio_file.name, handle, "audio/wav")},
            data={"synthesize": str(synthesize).lower()},
            timeout=180,
        )
    response.raise_for_status()
    return response.json()


def download_audio(audio_url: str) -> Path:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    out_path = TMP_DIR / f"voice_agent_reply_{uuid4().hex}.wav"
    with requests.get(audio_url, stream=True, timeout=180) as response:
        response.raise_for_status()
        with out_path.open("wb") as handle:
            shutil.copyfileobj(response.raw, handle)
    return out_path


def playback_response(payload: dict) -> None:
    audio_url = payload.get("audio_url")
    text = payload.get("text", "")

    if not audio_url:
        agi_command(f'SAY ALPHA "{text}" ""')
        return

    local_audio = download_audio(audio_url)
    try:
        base = local_audio.with_suffix("")
        agi_command(f'STREAM FILE "{base}" ""')
    finally:
        local_audio.unlink(missing_ok=True)


def record_turn() -> Path | None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    stem = TMP_DIR / f"voice_agent_input_{uuid4().hex}"
    result = agi_command(
        f'RECORD FILE "{stem}" "wav" "#" {RECORD_TIMEOUT_MS} 0 BEEP s={SILENCE_SECONDS}'
    )
    if "result=-1" in result:
        return None
    wav_path = stem.with_suffix(".wav")
    if not wav_path.exists():
        return None
    return wav_path


def main() -> None:
    agi_env = read_agi_env()
    caller_phone = agi_env.get("agi_callerid")
    api_base = agi_env.get("agi_arg_1") or os.getenv("VOICE_AGENT_API_BASE", "http://127.0.0.1:8000")

    start = post_json(api_base, "/sessions/start", {"caller_phone": caller_phone, "synthesize": True})
    session_id = start["session_id"]
    verbose(f"Voice agent session {session_id}")
    playback_response(start)

    while True:
        audio_path = record_turn()
        if not audio_path:
            verbose("No caller audio recorded, ending session.")
            break

        try:
            turn = post_audio(api_base, f"/sessions/{session_id}/audio-turn", audio_path, synthesize=True)
        finally:
            audio_path.unlink(missing_ok=True)

        transcript = turn.get("metadata", {}).get("transcript")
        if transcript:
            verbose(f"Caller transcript: {transcript}")

        playback_response(turn)

        if turn.get("end_call") or turn.get("escalate"):
            break


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as exc:
        verbose(f"Failed to reach voice agent API: {exc}")
