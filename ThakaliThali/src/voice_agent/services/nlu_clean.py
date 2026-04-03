from __future__ import annotations

import json
import re
from dataclasses import dataclass

from voice_agent.models import CallStep, Intent, NLUResult, SessionState


ORDER_PATTERN = re.compile(r"\b\d{4,10}\b")
DEVANAGARI_PATTERN = re.compile(r"[\u0900-\u097F]")

DEVANAGARI_ORDER_MARKERS = (
    "\u0911\u0930\u094d\u0921\u0930",
    "\u0906\u0930\u094d\u0921\u0930",
)
DEVANAGARI_UPDATE_MARKERS = (
    "\u0905\u092a\u0921\u0947\u091f",
    "\u0938\u094d\u0925\u093f\u0924\u093f",
    "\u0938\u094d\u091f\u0947\u091f\u0938",
    "\u091f\u094d\u0930\u0948\u0915",
    "\u091f\u094d\u0930\u0948\u0915\u093f\u0902\u0917",
    "\u0915\u0939\u093e\u0901",
    "\u0915\u094d\u092f\u093e",
    "\u0915\u092c",
    "\u092c\u0924\u093e\u0913",
    "\u092c\u0924\u093e\u0907\u090f",
    "\u092c\u0924\u093e\u092f\u0947",
)
DEVANAGARI_COMPLAINT_MARKERS = (
    "\u0936\u093f\u0915\u093e\u092f\u0924",
    "\u0916\u0930\u093e\u092c",
    "\u091f\u0942\u091f\u093e",
    "\u0915\u092e\u094d\u092a\u094d\u0932",
    "\u0915\u0902\u092a\u094d\u0932",
    "\u0915\u0941\u092e\u092a\u094d\u0932",
    "\u0930\u0947\u091c\u093f\u0938\u094d\u091f",
)

ENGLISH_ORDER_MARKERS = (
    "order status",
    "where is my order",
    "track my order",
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
)

ENGLISH_UPDATE_MARKERS = (
    "update",
    "status",
    "track",
    "tracking",
    "kab",
    "kahan",
    "kidhar",
    "kya",
    "batao",
    "bataye",
    "batayiye",
)

ENGLISH_COMPLAINT_MARKERS = (
    "complaint",
    "complain",
    "damaged",
    "broken",
    "issue",
    "problem",
    "register complaint",
    "shikayat",
    "sikayat",
    "kharab",
    "toota",
    "tuta",
    "galat item",
    "wrong item",
    "mera package kharab hai",
    "mera parcel kharab hai",
    "complaint karni hai",
    "complaint register karni hai",
    "shikayat karni hai",
    "mujhe complaint karni hai",
    "mujhe shikayat karni hai",
    "mera item kharab hai",
    "mera order damaged hai",
    "nahi aya",
    "nahin aya",
    "nahi aaya",
    "nahin aaya",
    "abhi tak nahi aya",
    "abhi tak nahin aya",
    "abhi tak nahi aaya",
    "abhi tak nahin aaya",
    "late delivery",
    "delivery late hai",
    "bahut late hai",
    "abhi tak deliver nahi hua",
    "abhi tak deliver nahi hui",
)

HINDI_ROMAN_MARKERS = (
    "mera",
    "mere",
    "meri",
    "mujhe",
    "mujhko",
    "order",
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
    "haan",
    "han",
    "nahi",
    "nahin",
    "dobara",
    "phir se",
    "ji",
    "karna",
    "karni",
    "karni hai",
    "kar do",
    "kar dijiye",
    "damaged",
    "package",
    "madad",
    "status",
)


class BaseNLUService:
    def analyze(self, text: str, state: SessionState) -> NLUResult:
        raise NotImplementedError


def detect_language(text: str) -> str:
    if DEVANAGARI_PATTERN.search(text):
        return "hi"

    lowered = text.lower()
    english_order_markers = (
        "where is my order",
        "track my order",
        "order status",
        "complaint registration",
        "register complaint",
        "i want to register complaint",
    )
    if any(phrase in lowered for phrase in english_order_markers):
        return "en"
    if any(marker in lowered for marker in HINDI_ROMAN_MARKERS):
        return "hi"
    if any(marker in text for marker in (*DEVANAGARI_ORDER_MARKERS, *DEVANAGARI_UPDATE_MARKERS, *DEVANAGARI_COMPLAINT_MARKERS)):
        return "hi"
    return "en"


class HeuristicNLUService(BaseNLUService):
    def analyze(self, text: str, state: SessionState) -> NLUResult:
        lowered = text.lower().strip()
        normalized = re.sub(r"\s+", " ", lowered)
        words = re.findall(r"\b[\w']+\b", lowered)
        language = detect_language(text)
        result = NLUResult(raw_text=text, language=language)
        order_match = ORDER_PATTERN.search(lowered) or ORDER_PATTERN.search(text)

        if any(term in lowered for term in ("human", "agent", "representative", "person")):
            result.wants_human = True

        if state.step == CallStep.WAITING_FOR_CONFIRMATION:
            positive_responses = {
                "yes",
                "haan",
                "ha",
                "han",
                "haan ji",
                "han ji",
                "yes please",
                "register it",
                "kar do",
                "kar dijiye",
                "register karo",
            }
            negative_responses = {
                "no",
                "nah",
                "nahi",
                "nahin",
                "nahi ji",
                "nahin ji",
                "don't",
                "dobara",
                "phir se",
                "again",
            }

            if normalized in positive_responses:
                result.confirmation = True
            elif normalized in negative_responses:
                result.confirmation = False

        has_order_markers = any(term in lowered for term in ENGLISH_ORDER_MARKERS) or any(
            marker in text for marker in DEVANAGARI_ORDER_MARKERS
        )
        has_update_markers = any(term in lowered for term in ENGLISH_UPDATE_MARKERS) or any(
            marker in text for marker in DEVANAGARI_UPDATE_MARKERS
        )
        has_complaint_markers = any(term in lowered for term in ENGLISH_COMPLAINT_MARKERS) or any(
            marker in text for marker in DEVANAGARI_COMPLAINT_MARKERS
        )

        if state.intent == Intent.COMPLAINT and state.step in {
            CallStep.WAITING_FOR_COMPLAINT,
            CallStep.WAITING_FOR_CONFIRMATION,
        }:
            result.intent = Intent.COMPLAINT
        elif has_complaint_markers:
            result.intent = Intent.COMPLAINT
        elif has_order_markers:
            result.intent = Intent.ORDER_STATUS
        elif order_match and has_update_markers:
            result.intent = Intent.ORDER_STATUS
        elif state.step == CallStep.WAITING_FOR_INTENT and order_match:
            result.intent = Intent.ORDER_STATUS
        elif state.step == CallStep.WAITING_FOR_INTENT and has_update_markers and not has_complaint_markers:
            result.intent = Intent.ORDER_STATUS
        elif state.step in {CallStep.WAITING_FOR_INTENT, CallStep.WAITING_FOR_ORDER_ID} and order_match:
            result.intent = Intent.ORDER_STATUS
        elif state.intent != Intent.UNKNOWN:
            result.intent = state.intent

        if order_match:
            result.order_id = order_match.group(0)

        if result.intent == Intent.COMPLAINT:
            result.complaint_text = text.strip()

        if any(term in lowered for term in ("angry", "frustrated", "bad", "worst", "bekaar")):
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
