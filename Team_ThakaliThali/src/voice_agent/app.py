from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from voice_agent.config import Settings, get_settings
from voice_agent.engine import ConversationEngine
from voice_agent.models import AgentResponse
from voice_agent.services.nlu_clean import (
    HeuristicNLUService,
    LocalQwenNLUService,
    QwenOmniNLUService,
)
from voice_agent.services.storage import JsonStorage
from voice_agent.services.stt import (
    BaseSTTService,
    FasterWhisperSTTService,
    HuggingFaceInferenceSTTService,
    MockSTTService,
)
from voice_agent.services.tts import (
    BaseTTSService,
    HuggingFaceInferenceTTSService,
    IndicParlerTTSService,
    MockTTSService,
    PiperTTSService,
    QwenOmniTTSService,
    WindowsSapiTTSService,
)


class VoiceAgentApplication:
    def __init__(
        self,
        settings: Settings | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.storage = JsonStorage(self.settings.data_dir)
        self.nlu = self._build_nlu()
        self.stt = self._build_stt()
        self.tts = self._build_tts()
        self.engine = ConversationEngine(self.nlu, self.storage)

    def start_session(self, caller_phone: str | None = None, synthesize: bool = True) -> AgentResponse:
        response = self.engine.start_session(caller_phone=caller_phone)
        return self._maybe_synthesize(response, synthesize=synthesize)

    def handle_text(self, session_id: str, text: str, synthesize: bool = True) -> AgentResponse:
        response = self.engine.handle_text(session_id, text)
        return self._maybe_synthesize(response, synthesize=synthesize)

    def handle_audio(self, session_id: str, audio_path: Path, synthesize: bool = True) -> AgentResponse:
        stt_result = self.stt.transcribe(audio_path)
        response = self.engine.handle_text(session_id, stt_result.text)
        response.metadata["transcript"] = stt_result.text
        response.metadata["detected_language"] = stt_result.language
        return self._maybe_synthesize(response, synthesize=synthesize)

    def _maybe_synthesize(self, response: AgentResponse, synthesize: bool) -> AgentResponse:
        if not synthesize:
            return response
        out_path = self.settings.output_dir / f"{response.session_id}-{uuid4().hex[:8]}.wav"
        audio_path = self.tts.synthesize(response.text, out_path, response.language)
        response.audio_path = str(audio_path)
        return response

    def _build_nlu(self):
        if self.settings.nlu_mode == "omni":
            return QwenOmniNLUService(
                self.settings.omni_model,
                device_map=self.settings.omni_device_map,
                torch_dtype=self.settings.omni_torch_dtype,
                hf_token=self.settings.hf_token,
            )
        if self.settings.nlu_mode == "qwen":
            return LocalQwenNLUService(self.settings.qwen_model)
        return HeuristicNLUService()

    def _build_stt(self) -> BaseSTTService:
        if self.settings.stt_mode == "hf_inference":
            return HuggingFaceInferenceSTTService(
                hf_token=self.settings.hf_token or "",
                model_name=self.settings.hf_stt_model,
                provider=self.settings.hf_stt_provider,
                timeout=self.settings.hf_stt_timeout,
            )
        if self.settings.stt_mode == "whisper":
            return FasterWhisperSTTService(
                self.settings.whisper_model,
                device=self.settings.whisper_device,
                compute_type=self.settings.whisper_compute_type,
            )
        return MockSTTService()

    def _build_tts(self) -> BaseTTSService:
        if self.settings.tts_mode == "hf_inference":
            return HuggingFaceInferenceTTSService(
                hf_token=self.settings.hf_token or "",
                model_name=self.settings.hf_tts_model or "microsoft/speecht5_tts",
                provider=self.settings.hf_tts_provider,
                voice=self.settings.hf_tts_voice,
                timeout=self.settings.hf_tts_timeout,
            )
        if self.settings.tts_mode == "omni":
            return QwenOmniTTSService(
                self.settings.omni_model,
                device_map=self.settings.omni_device_map,
                torch_dtype=self.settings.omni_torch_dtype,
                voice=self.settings.omni_voice,
                hf_token=self.settings.hf_token,
            )
        if self.settings.tts_mode == "indic_parler":
            return IndicParlerTTSService(self.settings.indic_parler_model)
        if self.settings.tts_mode == "sapi":
            return WindowsSapiTTSService(self.settings.sapi_voice_hint)
        if self.settings.tts_mode == "piper":
            if not self.settings.piper_exe or not self.settings.piper_voice:
                raise RuntimeError(
                    "Piper mode selected but VOICE_AGENT_PIPER_EXE or VOICE_AGENT_PIPER_VOICE is missing."
                )
            return PiperTTSService(self.settings.piper_exe, self.settings.piper_voice)
        return MockTTSService()
