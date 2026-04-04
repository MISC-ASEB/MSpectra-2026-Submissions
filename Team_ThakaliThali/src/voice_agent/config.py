from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class Settings:
    mode: str = os.getenv("VOICE_AGENT_MODE", "mock")
    nlu_mode: str = os.getenv("VOICE_AGENT_NLU_MODE", "heuristic")
    stt_mode: str = os.getenv("VOICE_AGENT_STT_MODE", "mock")
    tts_mode: str = os.getenv("VOICE_AGENT_TTS_MODE", "mock")
    data_dir: Path = Path(os.getenv("VOICE_AGENT_DATA_DIR", "data"))
    output_dir: Path = Path(os.getenv("VOICE_AGENT_OUTPUT_DIR", "generated_audio"))
    qwen_model: str = os.getenv("VOICE_AGENT_QWEN_MODEL", "Qwen/Qwen2.5-3B-Instruct")
    omni_model: str = os.getenv("VOICE_AGENT_OMNI_MODEL", "Qwen/Qwen2.5-Omni-3B")
    omni_device_map: str = os.getenv("VOICE_AGENT_OMNI_DEVICE_MAP", "auto")
    omni_torch_dtype: str = os.getenv("VOICE_AGENT_OMNI_TORCH_DTYPE", "auto")
    omni_voice: str = os.getenv("VOICE_AGENT_OMNI_VOICE", "Chelsie")
    hf_tts_model: str | None = os.getenv("VOICE_AGENT_HF_TTS_MODEL", "hexgrad/Kokoro-82M")
    hf_tts_provider: str | None = os.getenv("VOICE_AGENT_HF_TTS_PROVIDER", "replicate")
    hf_tts_voice: str | None = os.getenv("VOICE_AGENT_HF_TTS_VOICE", "af_nicole")
    hf_tts_timeout: float = float(os.getenv("VOICE_AGENT_HF_TTS_TIMEOUT", "120"))
    hf_stt_model: str | None = os.getenv(
        "VOICE_AGENT_HF_STT_MODEL",
        "openai/whisper-large-v3",
    )
    hf_stt_provider: str | None = os.getenv("VOICE_AGENT_HF_STT_PROVIDER", "fal-ai")
    hf_stt_timeout: float = float(os.getenv("VOICE_AGENT_HF_STT_TIMEOUT", "120"))
    whisper_model: str = os.getenv("VOICE_AGENT_WHISPER_MODEL", "large-v3")
    whisper_device: str = os.getenv("VOICE_AGENT_WHISPER_DEVICE", "cpu")
    whisper_compute_type: str = os.getenv("VOICE_AGENT_WHISPER_COMPUTE_TYPE", "int8")
    cors_origins: str = os.getenv("VOICE_AGENT_CORS_ORIGINS", "*")
    indic_parler_model: str = os.getenv(
        "VOICE_AGENT_INDIC_PARLER_MODEL",
        "ai4bharat/indic-parler-tts",
    )
    sapi_voice_hint: str | None = os.getenv("VOICE_AGENT_SAPI_VOICE_HINT")
    piper_exe: str | None = os.getenv("VOICE_AGENT_PIPER_EXE")
    piper_voice: str | None = os.getenv("VOICE_AGENT_PIPER_VOICE")
    hf_token: str | None = os.getenv("HF_TOKEN")

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
