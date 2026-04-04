from __future__ import annotations

import unicodedata
from uuid import uuid4

from voice_agent.models import (
    AgentResponse,
    CallStep,
    ComplaintRecord,
    Intent,
    SessionState,
)
from voice_agent.services.nlu import BaseNLUService
from voice_agent.services.storage import JsonStorage
from voice_agent.templates import render


class ConversationEngine:
    def __init__(self, nlu: BaseNLUService, storage: JsonStorage) -> None:
        self.nlu = nlu
        self.storage = storage
        self.sessions: dict[str, SessionState] = {}

    def start_session(self, caller_phone: str | None = None) -> AgentResponse:
        state = SessionState(step=CallStep.WAITING_FOR_LANGUAGE, caller_phone=caller_phone)
        self.sessions[state.session_id] = state
        text = render("language_menu", "en")
        state.add_agent_turn(text, "en")
        return AgentResponse(
            session_id=state.session_id,
            text=text,
            language="en",
            step=state.step,
        )

    def get_state(self, session_id: str) -> SessionState:
        if session_id not in self.sessions:
            raise KeyError(f"Unknown session_id: {session_id}")
        return self.sessions[session_id]

    def handle_text(self, session_id: str, text: str) -> AgentResponse:
        state = self.get_state(session_id)
        analysis = self.nlu.analyze(text, state)
        active_language = state.language

        if self._is_gratitude_message(text):
            state.step = CallStep.DONE
            reply = render("thanks_reply", active_language)
            state.add_user_turn(text, active_language)
            state.add_agent_turn(reply, active_language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=active_language,
                step=state.step,
                end_call=True,
            )

        # Once the caller has selected a language, keep the session locked to it.
        # This prevents mixed-script or code-mixed turns from flipping responses
        # between English and Hindi mid-conversation.
        if state.step == CallStep.WAITING_FOR_LANGUAGE:
            state.language = analysis.language or state.language
        else:
            analysis.language = active_language
            state.language = active_language
        state.sentiment = analysis.sentiment
        state.wants_human = analysis.wants_human
        state.add_user_turn(text, state.language)

        if state.step == CallStep.WAITING_FOR_LANGUAGE:
            language_reply = self._handle_language_selection(state, text, analysis)
            if language_reply is not None:
                return language_reply

        if analysis.wants_human:
            state.step = CallStep.ESCALATED
            reply = render("escalate", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
                escalate=True,
                end_call=True,
            )

        if analysis.intent != Intent.UNKNOWN and analysis.intent != state.intent:
            state.intent = analysis.intent
            if analysis.intent == Intent.ORDER_STATUS:
                state.complaint_text = None
            if analysis.intent == Intent.COMPLAINT:
                # Keep order_id if already known because a complaint may still reference it.
                pass

        if analysis.order_id:
            state.order_id = analysis.order_id

        if (
            analysis.complaint_text
            and analysis.intent == Intent.COMPLAINT
            and not (
                state.step == CallStep.WAITING_FOR_CONFIRMATION
                and analysis.confirmation is not None
            )
        ):
            complaint_text = analysis.complaint_text.strip()
            if not self._is_generic_complaint_request(complaint_text):
                state.complaint_text = complaint_text

        if state.intent == Intent.ORDER_STATUS:
            return self._handle_order_status(state)

        if state.intent == Intent.COMPLAINT:
            return self._handle_complaint(state, analysis.confirmation)

        reply = render("ask_intent", state.language)
        state.step = CallStep.WAITING_FOR_INTENT
        state.add_agent_turn(reply, state.language)
        return AgentResponse(
            session_id=state.session_id,
            text=reply,
            language=state.language,
            step=state.step,
        )

    @staticmethod
    def _is_generic_complaint_request(text: str) -> bool:
        lowered = text.lower().strip()
        normalized = unicodedata.normalize("NFKC", text).lower().strip()

        generic_phrases = {
            "complaint",
            "complain",
            "issue",
            "problem",
            "register complaint",
            "complaint register karni hai",
            "complaint karni hai",
            "shikayat",
            "sikayat",
            "shikayat karni hai",
            "mujhe complaint karni hai",
            "mujhe shikayat karni hai",
            "file complaint",
            "raise complaint",
        }
        if lowered in generic_phrases or normalized in generic_phrases:
            return True

        generic_markers = (
            "complaint",
            "complain",
            "shikayat",
            "sikayat",
            "register",
            "raise complaint",
            "file complaint",
            "problem",
            "issue",
            "कम्प्ल",
            "कंप्ल",
            "कुमप्ल",
            "रेजिस्ट",
            "शिकायत",
        )
        detail_markers = (
            "damaged",
            "broken",
            "wrong item",
            "not working",
            "late",
            "delay",
            "missing",
            "defect",
            "defective",
            "kharab",
            "toota",
            "tuta",
            "phata",
            "गलत",
            "खराब",
            "टूटा",
            "फटा",
            "डैमेज",
            "damage",
            "damaj",
        )

        has_generic = any(marker in lowered for marker in generic_markers) or any(
            marker in normalized for marker in generic_markers
        )
        has_detail = any(marker in lowered for marker in detail_markers) or any(
            marker in normalized for marker in detail_markers
        )

        word_count = len(lowered.split())
        if has_generic and not has_detail and word_count <= 8:
            return True
        return False

    @staticmethod
    def _is_gratitude_message(text: str) -> bool:
        lowered = unicodedata.normalize("NFKC", text).lower().strip()
        gratitude_phrases = {
            "thank you",
            "thanks",
            "thanks a lot",
            "thankyou",
            "thank u",
            "thx",
            "dhanyavaad",
            "dhanyawad",
            "shukriya",
            "bahut shukriya",
            "thank you so much",
        }
        return lowered in gratitude_phrases

    def _handle_language_selection(self, state: SessionState, text: str, analysis) -> AgentResponse | None:
        lowered = text.lower().strip()
        normalized = unicodedata.normalize("NFKC", text).lower().strip()

        english_tokens = (
            "1",
            "one",
            "first",
            "option 1",
            "option one",
            "press 1",
            "english",
            "angrezi",
            "inglish",
            "inglis",
            "ek",
            "एक",
        )
        hindi_tokens = (
            "2",
            "two",
            "too",
            "to",
            "tu",
            "second",
            "option 2",
            "option two",
            "press 2",
            "do",
            "doe",
            "hindi",
            "hindee",
            "hindi mein",
            "hindi me",
            "दो",
            "हिंदी",
            "हिन्दी",
        )

        wants_english = any(token in lowered for token in english_tokens) or any(
            token in normalized for token in ("1", "१", "एक")
        )
        wants_hindi = any(token in lowered for token in hindi_tokens) or any(
            token in normalized for token in ("2", "२", "दो", "हिंदी", "हिन्दी")
        )

        # Prefer Hindi whenever any "2/Hindi" cue is present, even if English words
        # also appear in the same transcript because of playback bleed or noisy ASR.
        if not wants_hindi and analysis.language == "hi" and not (
            analysis.intent != Intent.UNKNOWN or analysis.order_id or analysis.complaint_text
        ):
            wants_hindi = True
        if wants_hindi:
            wants_english = False

        if wants_english and not wants_hindi:
            state.language = "en"
            state.step = CallStep.WAITING_FOR_INTENT
            reply = render("ask_intent", state.language)
        elif wants_hindi:
            state.language = "hi"
            state.step = CallStep.WAITING_FOR_INTENT
            reply = render("ask_intent", state.language)
        elif analysis.intent != Intent.UNKNOWN or analysis.order_id or analysis.complaint_text:
            state.step = CallStep.WAITING_FOR_INTENT
            return None
        else:
            reply = render("language_invalid", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
            )

        state.add_agent_turn(reply, state.language)
        return AgentResponse(
            session_id=state.session_id,
            text=reply,
            language=state.language,
            step=state.step,
        )

    def _handle_order_status(self, state: SessionState) -> AgentResponse:
        if not state.order_id:
            state.step = CallStep.WAITING_FOR_ORDER_ID
            reply = render("ask_order_id", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
            )

        order = self.storage.get_order(state.order_id)
        if not order:
            state.step = CallStep.WAITING_FOR_ORDER_ID
            reply = render("order_status_missing", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
            )

        state.step = CallStep.PROVIDING_ORDER_STATUS
        reply = render(
            "order_status_found",
            state.language,
            order_id=order.order_id,
            summary=order.summary,
            status=order.status,
            eta=order.eta,
        )
        state.add_agent_turn(reply, state.language)
        return AgentResponse(
            session_id=state.session_id,
            text=reply,
            language=state.language,
            step=state.step,
        )

    def _handle_complaint(
        self,
        state: SessionState,
        confirmation: bool | None,
    ) -> AgentResponse:
        if state.step == CallStep.WAITING_FOR_CONFIRMATION and confirmation is not None:
            if confirmation:
                complaint = ComplaintRecord(
                    complaint_id=f"CMP-{uuid4().hex[:8].upper()}",
                    session_id=state.session_id,
                    language=state.language,
                    order_id=state.order_id,
                    description=state.complaint_text or "No description provided",
                    sentiment=state.sentiment,
                )
                self.storage.save_complaint(complaint)
                state.step = CallStep.COMPLAINT_REGISTERED
                reply = render(
                    "complaint_registered",
                    state.language,
                    complaint_id=complaint.complaint_id,
                )
                state.add_agent_turn(reply, state.language)
                return AgentResponse(
                    session_id=state.session_id,
                    text=reply,
                    language=state.language,
                    step=state.step,
                )

            state.complaint_text = None
            state.step = CallStep.WAITING_FOR_COMPLAINT
            reply = render("complaint_retry", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
            )

        if state.step == CallStep.WAITING_FOR_CONFIRMATION and confirmation is None:
            reply = render("confirm_complaint_repeat", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
            )

        if not state.complaint_text:
            state.step = CallStep.WAITING_FOR_COMPLAINT
            reply = render("ask_complaint", state.language)
            state.add_agent_turn(reply, state.language)
            return AgentResponse(
                session_id=state.session_id,
                text=reply,
                language=state.language,
                step=state.step,
            )

        state.step = CallStep.WAITING_FOR_CONFIRMATION
        reply = render("confirm_complaint", state.language)
        state.add_agent_turn(reply, state.language)
        return AgentResponse(
            session_id=state.session_id,
            text=reply,
            language=state.language,
            step=state.step,
        )
