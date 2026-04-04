from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import requests


@dataclass(slots=True)
class STTResult:
    text: str
    language: str = "en"


class BaseSTTService:
    def transcribe(self, audio_path: Path) -> STTResult:
        raise NotImplementedError


class MockSTTService(BaseSTTService):
    def transcribe(self, audio_path: Path) -> STTResult:
        txt_sidecar = audio_path.with_suffix(".txt")
        if txt_sidecar.exists():
            return STTResult(text=txt_sidecar.read_text(encoding="utf-8").strip())
        return STTResult(
            text="Audio transcription unavailable in mock mode. Use the text endpoint instead."
        )


class FasterWhisperSTTService(BaseSTTService):
    def __init__(
        self,
        model_name: str,
        device: str = "cpu",
        compute_type: str = "int8",
    ) -> None:
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise RuntimeError(
                "faster-whisper is not installed. Install it before using whisper mode."
            ) from exc
        self.model = WhisperModel(
            model_name,
            device=device,
            compute_type=compute_type,
        )

    def transcribe(self, audio_path: Path) -> STTResult:
        segments, info = self.model.transcribe(str(audio_path), vad_filter=True)
        text = " ".join(segment.text.strip() for segment in segments).strip()
        language = getattr(info, "language", "en") or "en"
        return STTResult(text=text, language=language)


class HuggingFaceInferenceSTTService(BaseSTTService):
    def __init__(
        self,
        hf_token: str,
        model_name: str | None = None,
        provider: str | None = "hf-inference",
        timeout: float = 120.0,
    ) -> None:
        if not hf_token:
            raise RuntimeError("HF_TOKEN is required for hf_inference STT mode.")
        self.hf_token = hf_token
        self.provider = provider or "fal-ai"
        self.model_name = model_name or "openai/whisper-large-v3"
        self.timeout = timeout

    def transcribe(self, audio_path: Path) -> STTResult:
        url = f"https://router.huggingface.co/{self.provider}/models/{self.model_name}"
        headers = {
            "Authorization": f"Bearer {self.hf_token}",
            "Content-Type": self._content_type_for(audio_path),
        }
        response = requests.post(
            url,
            headers=headers,
            data=audio_path.read_bytes(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        text = (payload.get("text") or "").strip()
        chunks = payload.get("chunks") or []
        language = "en"
        for chunk in chunks:
            chunk_lang = chunk.get("language") if isinstance(chunk, dict) else None
            if chunk_lang:
                language = chunk_lang
                break
        return STTResult(text=text, language=language)

    @staticmethod
    def _content_type_for(audio_path: Path) -> str:
        suffix = audio_path.suffix.lower()
        if suffix == ".m4a":
            return "audio/m4a"
        if suffix == ".wav":
            return "audio/wav"
        if suffix == ".mp3":
            return "audio/mpeg"
        if suffix == ".flac":
            return "audio/flac"
        if suffix == ".ogg":
            return "audio/ogg"
        if suffix == ".webm":
            return "audio/webm"
        return "audio/x-audio"
