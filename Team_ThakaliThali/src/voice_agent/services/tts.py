from __future__ import annotations

import platform
import struct
import subprocess
import wave
from pathlib import Path


class BaseTTSService:
    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        raise NotImplementedError


class MockTTSService(BaseTTSService):
    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        txt_path = out_path.with_suffix(".txt")
        txt_path.write_text(text, encoding="utf-8")
        self._write_silent_wav(out_path, seconds=1.5)
        return out_path

    @staticmethod
    def _write_silent_wav(path: Path, seconds: float) -> None:
        sample_rate = 16000
        frame_count = int(sample_rate * seconds)
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(sample_rate)
            silence = struct.pack("<h", 0)
            for _ in range(frame_count):
                handle.writeframesraw(silence)


class PiperTTSService(BaseTTSService):
    def __init__(self, piper_exe: str, voice_model: str) -> None:
        self.piper_exe = piper_exe
        self.voice_model = voice_model

    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        cmd = [
            self.piper_exe,
            "--model",
            self.voice_model,
            "--output_file",
            str(out_path),
        ]
        subprocess.run(
            cmd,
            input=text.encode("utf-8"),
            check=True,
        )
        return out_path


class HuggingFaceInferenceTTSService(BaseTTSService):
    def __init__(
        self,
        hf_token: str,
        model_name: str = "microsoft/speecht5_tts",
        provider: str | None = "hf-inference",
        voice: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        if not hf_token:
            raise RuntimeError(
                "HF_TOKEN is required for hf_inference TTS mode."
            )
        try:
            from huggingface_hub import InferenceClient
        except ImportError as exc:
            raise RuntimeError(
                "huggingface_hub is required for hf_inference TTS mode."
            ) from exc

        self.client = InferenceClient(
            provider=provider or "hf-inference",
            api_key=hf_token,
            timeout=timeout,
        )
        self.model_name = model_name
        self.voice = voice

    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        extra_body: dict[str, object] | None = None
        if self.voice:
            extra_body = {"voice": self.voice}
        audio = self.client.text_to_speech(
            text=text,
            model=self.model_name,
            extra_body=extra_body,
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(audio)
        return out_path


class WindowsSapiTTSService(BaseTTSService):
    def __init__(self, voice_hint: str | None = None) -> None:
        if platform.system() != "Windows":
            raise RuntimeError("Windows SAPI TTS is only available on Windows.")
        try:
            import pythoncom
            import win32com.client
        except ImportError as exc:
            raise RuntimeError(
                "pywin32 is not installed. Install it before using SAPI mode."
            ) from exc

        self.pythoncom = pythoncom
        self.win32com_client = win32com.client
        self.voice_hint = voice_hint.lower() if voice_hint else None

    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.pythoncom.CoInitialize()
        try:
            speaker = self.win32com_client.Dispatch("SAPI.SpVoice")
            stream = self.win32com_client.Dispatch("SAPI.SpFileStream")
            self._select_voice(speaker, language)
            stream.Open(str(out_path), 3, False)
            speaker.AudioOutputStream = stream
            speaker.Speak(text)
            stream.Close()
            return out_path
        finally:
            self.pythoncom.CoUninitialize()

    def _select_voice(self, speaker, language: str) -> None:
        voices = list(speaker.GetVoices())
        if not voices:
            return

        candidates: list[tuple[str, object]] = []
        for voice in voices:
            description = voice.GetDescription()
            candidates.append((description.lower(), voice))

        if self.voice_hint:
            for description, voice in candidates:
                if self.voice_hint in description:
                    speaker.Voice = voice
                    return

        if language == "hi":
            hindi_keywords = ("india", "hindi", "heera", "hemant")
            for description, voice in candidates:
                if any(keyword in description for keyword in hindi_keywords):
                    speaker.Voice = voice
                    return

        speaker.Voice = candidates[0][1]


class IndicParlerTTSService(BaseTTSService):
    def __init__(self, model_name: str) -> None:
        try:
            import soundfile as sf
            from parler_tts import ParlerTTSForConditionalGeneration
            from transformers import AutoTokenizer
        except ImportError as exc:
            raise RuntimeError(
                "Indic Parler TTS dependencies are missing. Install parler-tts, transformers, torch, and soundfile."
            ) from exc

        self.sf = sf
        self.AutoTokenizer = AutoTokenizer
        self.ParlerTTSForConditionalGeneration = ParlerTTSForConditionalGeneration
        self.tokenizer = self.AutoTokenizer.from_pretrained(model_name)
        self.model = self.ParlerTTSForConditionalGeneration.from_pretrained(model_name)
        self.model_name = model_name

    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        description = self._description_for_language(language)
        desc_ids = self.tokenizer(description, return_tensors="pt").input_ids.to(
            self.model.device
        )
        prompt_ids = self.tokenizer(text, return_tensors="pt").input_ids.to(
            self.model.device
        )
        audio = self.model.generate(input_ids=desc_ids, prompt_input_ids=prompt_ids)
        audio_arr = audio.cpu().numpy().squeeze()
        sampling_rate = getattr(self.model.config, "sampling_rate", 24000)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.sf.write(out_path, audio_arr, sampling_rate)
        return out_path

    @staticmethod
    def _description_for_language(language: str) -> str:
        if language == "hi":
            return (
                "A clear, friendly Indian customer support executive speaks Hindi with a calm tone "
                "and natural pacing in a call center environment."
            )
        return (
            "A clear, friendly customer support executive speaks English with a calm tone "
            "and natural pacing in a call center environment."
        )


class QwenOmniTTSService(BaseTTSService):
    SYSTEM_PROMPT = (
        "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, "
        "capable of perceiving auditory and visual inputs, as well as generating text and speech."
    )

    def __init__(
        self,
        model_name: str,
        device_map: str = "auto",
        torch_dtype: str = "auto",
        voice: str = "Chelsie",
        hf_token: str | None = None,
    ) -> None:
        try:
            import soundfile as sf
            import torch
            from transformers import (
                Qwen2_5OmniForConditionalGeneration,
                Qwen2_5OmniProcessor,
            )
        except ImportError as exc:
            raise RuntimeError(
                "transformers with Qwen2.5-Omni support is required for omni TTS mode."
            ) from exc

        self.sf = sf
        self.torch = torch
        self.voice = voice
        dtype = self._resolve_dtype(torch_dtype)
        self.model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
            model_name,
            torch_dtype=dtype,
            device_map=device_map,
            enable_audio_output=True,
            token=hf_token,
        )
        self.processor = Qwen2_5OmniProcessor.from_pretrained(
            model_name,
            token=hf_token,
        )

    def synthesize(self, text: str, out_path: Path, language: str = "en") -> Path:
        conversation = [
            {
                "role": "system",
                "content": [{"type": "text", "text": self.SYSTEM_PROMPT}],
            },
            {
                "role": "user",
                "content": [{"type": "text", "text": text}],
            },
        ]
        inputs = self.processor.apply_chat_template(
            conversation,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        ).to(self.model.thinker.device)
        _, audio = self.model.generate(
            **inputs,
            return_audio=True,
            spk=self.voice,
            thinker_do_sample=False,
            talker_do_sample=True,
        )
        audio_arr = audio.reshape(-1).detach().cpu().numpy()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.sf.write(out_path, audio_arr, 24000)
        return out_path

    def _resolve_dtype(self, value: str):
        if value == "auto":
            return "auto"
        return getattr(self.torch, value)
