from __future__ import annotations

import json
import re
from dataclasses import dataclass

from voice_agent.models import CallStep, Intent, NLUResult, SessionState


ORDER_PATTERN = re.compile(r"\b\d{4,10}\b")


class BaseNLUService:
    def analyze(self, text: str, state: SessionState) -> NLUResult:
        raise NotImplementedError


def detect_language(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    lowered = text.lower()
    english_order_markers = [
        "where is my order",
        "track my order",
        "order status",
        "complaint registration",
        "register complaint",
        "i want to register complaint",
    ]
    if any(phrase in lowered for phrase in english_order_markers):
        return "en"
    hindi_markers = [
        "mera",
        "mere",
        "meri",
        "mujhe",
        "mujhko",
        "order",
        "ऑर्डर",
        "parcel",
        "shipment",
        "kab",
        "kahan",
        "kidhar",
        "kya",
        "hai",
        "aayega",
        "aayegi",
        "update",
        "tracking",
        "batao",
        "bataye",
        "batayiye",
        "track",
        "complaint",
        "shikayat",
        "register",
        "karna",
        "karni",
        "karni hai",
        "kar do",
        "kar dijiye",
        "damaged",
        "package",
        "madad",
        "status",
    ]
    if any(word in lowered for word in hindi_markers):
        return "hi"
    return "en"


class HeuristicNLUService(BaseNLUService):
    def analyze(self, text: str, state: SessionState) -> NLUResult:
        lowered = text.lower().strip()
        words = re.findall(r"\b[\w']+\b", lowered)
        language = detect_language(text)
        result = NLUResult(raw_text=text, language=language)

        if any(term in lowered for term in ["human", "agent", "representative", "person"]):
            result.wants_human = True

        if any(term in words for term in ["yes", "haan", "ha", "han"]) or any(
            phrase in lowered for phrase in ["confirm", "register it", "kar do", "kar dijiye"]
        ):
            result.confirmation = True
        if any(term in words for term in ["no", "nah", "nahi"]) or any(
            phrase in lowered for phrase in ["don't", "dobara"]
        ):
            result.confirmation = False

        order_markers = [
            "order status",
            "where is my order",
            "track",
            "status",
            "kab aayega",
            "mera order",
            "mere order",
            "meri order",
            "order ka update",
            "order update",
            "parcel update",
            "mera parcel",
            "mere parcel",
            "mera shipment",
            "mere shipment",
            "order kahan hai",
            "order kidhar hai",
            "update batao",
            "update bataye",
            "update batayiye",
            "status batao",
            "status bataye",
            "status batayiye",
            "tracking batao",
            "tracking bataye",
            "tracking batayiye",
            "order number",
            "order ka status",
            "mere order ka update",
            "mere order ka status",
            "mera order ka update",
            "mera order ka status",
            "ऑर्डर",
            "अपडेट",
            "स्थिति",
            "मेरा ऑर्डर",
            "मेरे ऑर्डर",
            "ऑर्डर का अपडेट",
            "ऑर्डर का स्टेटस",
            "ऑर्डर कहाँ है",
            "ऑर्डर की स्थिति",
        ]
        complaint_markers = [
            "complaint",
            "damaged",
            "broken",
            "issue",
            "problem",
            "register complaint",
            "shikayat",
            "kharab",
            "toota",
            "tuta",
            "galat item",
            "wrong item",
            "mera package kharab hai",
            "mera parcel kharab hai",
            "शिकायत",
            "खराब",
            "टूटा",
        ]

        if any(term in lowered for term in order_markers):
            result.intent = Intent.ORDER_STATUS
        elif any(term in lowered for term in complaint_markers):
            result.intent = Intent.COMPLAINT
        elif re.search(r"[\u0900-\u097F]", text) and any(
            term in text for term in ["ऑर्डर", "अपडेट", "स्थिति", "कहाँ", "स्टेटस"]
        ):
            result.intent = Intent.ORDER_STATUS
        elif "order" in lowered and any(
            term in lowered
            for term in ["update", "status", "track", "tracking", "kab", "kahan", "kidhar", "batao", "bataye", "batayiye"]
        ):
            result.intent = Intent.ORDER_STATUS
        elif state.step in {CallStep.WAITING_FOR_INTENT, CallStep.WAITING_FOR_ORDER_ID} and (
            ("order" in lowered or "parcel" in lowered or "shipment" in lowered or "ऑर्डर" in text)
            and (ORDER_PATTERN.search(lowered) or ORDER_PATTERN.search(text))
        ):
            result.intent = Intent.ORDER_STATUS
        elif state.intent != Intent.UNKNOWN:
            result.intent = state.intent

        match = ORDER_PATTERN.search(lowered)
        if match:
            result.order_id = match.group(0)

        if result.intent == Intent.COMPLAINT:
            result.complaint_text = text.strip()

        if any(term in lowered for term in ["angry", "frustrated", "bad", "worst", "bekaar"]):
            result.sentiment = "negative"

        return result


@dataclass(slots=True)
class LocalQwenNLUService(BaseNLUService):
    model_name: str

    def __post_init__(self) -> None:
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as exc:
            raise RuntimeError(
                "transformers is not installed. Install transformers, torch, and accelerate."
            ) from exc
        self.AutoModelForCausalLM = AutoModelForCausalLM
        self.AutoTokenizer = AutoTokenizer
        self.tokenizer = self.AutoTokenizer.from_pretrained(self.model_name)
        self.model = self.AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype="auto",
            device_map="auto",
        )
        self.fallback = HeuristicNLUService()

    def analyze(self, text: str, state: SessionState) -> NLUResult:
        prompt = self._build_prompt(text, state)
        messages = [
            {"role": "system", "content": "Return valid JSON only."},
            {"role": "user", "content": prompt},
        ]
        try:
            rendered = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )
            inputs = self.tokenizer([rendered], return_tensors="pt").to(self.model.device)
            outputs = self.model.generate(**inputs, max_new_tokens=256)
            generated = outputs[0][inputs.input_ids.shape[1] :]
            raw = self.tokenizer.decode(generated, skip_special_tokens=True).strip()
            payload = self._extract_json(raw)
            return NLUResult(
                raw_text=text,
                intent=Intent(payload.get("intent", "unknown")),
                language=payload.get("language") or detect_language(text),
                order_id=payload.get("order_id"),
                complaint_text=payload.get("complaint_text"),
                wants_human=bool(payload.get("wants_human", False)),
                confirmation=payload.get("confirmation"),
                sentiment=payload.get("sentiment", "neutral"),
                entities=payload,
            )
        except Exception:
            return self.fallback.analyze(text, state)

    def _build_prompt(self, text: str, state: SessionState) -> str:
        return (
            "You are an extraction engine for a phone support bot.\n"
            "Supported intents are exactly: order_status, complaint_registration, unknown.\n"
            "Detect language as hi or en.\n"
            "If the user wants a human agent, set wants_human true.\n"
            "If the user confirms, confirmation=true. If the user rejects, confirmation=false.\n"
            "Extract order_id if present.\n"
            "Extract complaint_text only when relevant.\n"
            "Return JSON with keys: intent, language, order_id, complaint_text, wants_human, confirmation, sentiment.\n"
            f"Current state intent: {state.intent.value}\n"
            f"Current step: {state.step.value}\n"
            f"User text: {text}"
        )

    @staticmethod
    def _extract_json(raw: str) -> dict:
        match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in model output")
        return json.loads(match.group(0))


@dataclass(slots=True)
class QwenOmniNLUService(BaseNLUService):
    model_name: str
    device_map: str = "auto"
    torch_dtype: str = "auto"
    hf_token: str | None = None

    def __post_init__(self) -> None:
        try:
            import torch
            from transformers import (
                Qwen2_5OmniProcessor,
                Qwen2_5OmniThinkerForConditionalGeneration,
            )
        except ImportError as exc:
            raise RuntimeError(
                "transformers with Qwen2.5-Omni support is required for omni mode."
            ) from exc

        self.torch = torch
        self.Qwen2_5OmniProcessor = Qwen2_5OmniProcessor
        self.Qwen2_5OmniThinkerForConditionalGeneration = (
            Qwen2_5OmniThinkerForConditionalGeneration
        )
        dtype = self._resolve_dtype()
        self.model = self.Qwen2_5OmniThinkerForConditionalGeneration.from_pretrained(
            self.model_name,
            torch_dtype=dtype,
            device_map=self.device_map,
            token=self.hf_token,
        )
        self.processor = self.Qwen2_5OmniProcessor.from_pretrained(
            self.model_name,
            token=self.hf_token,
        )
        self.fallback = HeuristicNLUService()

    def analyze(self, text: str, state: SessionState) -> NLUResult:
        prompt = self._build_prompt(text, state)
        conversation = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": "You are a JSON extraction engine. Return valid JSON only.",
                    }
                ],
            },
            {
                "role": "user",
                "content": [{"type": "text", "text": prompt}],
            },
        ]
        try:
            inputs = self.processor.apply_chat_template(
                conversation,
                add_generation_prompt=True,
                tokenize=True,
                return_dict=True,
                return_tensors="pt",
            ).to(self.model.device)
            text_ids = self.model.generate(**inputs, max_new_tokens=256)
            raw = self.processor.batch_decode(
                text_ids,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False,
            )[0]
            payload = self._extract_json(raw)
            return NLUResult(
                raw_text=text,
                intent=Intent(payload.get("intent", "unknown")),
                language=payload.get("language") or detect_language(text),
                order_id=payload.get("order_id"),
                complaint_text=payload.get("complaint_text"),
                wants_human=bool(payload.get("wants_human", False)),
                confirmation=payload.get("confirmation"),
                sentiment=payload.get("sentiment", "neutral"),
                entities=payload,
            )
        except Exception:
            return self.fallback.analyze(text, state)

    def _build_prompt(self, text: str, state: SessionState) -> str:
        return (
            "Extract support call information and return only JSON.\n"
            "Supported intents are exactly: order_status, complaint_registration, unknown.\n"
            "Language must be hi or en.\n"
            "If the user wants a human agent, set wants_human true.\n"
            "If the user confirms, confirmation=true. If the user rejects, confirmation=false.\n"
            "Extract order_id if present.\n"
            "Extract complaint_text only when relevant.\n"
            "JSON keys: intent, language, order_id, complaint_text, wants_human, confirmation, sentiment.\n"
            f"Current state intent: {state.intent.value}\n"
            f"Current step: {state.step.value}\n"
            f"User text: {text}"
        )

    def _resolve_dtype(self):
        if self.torch_dtype == "auto":
            return "auto"
        return getattr(self.torch, self.torch_dtype)

    @staticmethod
    def _extract_json(raw: str) -> dict:
        match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in model output")
        return json.loads(match.group(0))
