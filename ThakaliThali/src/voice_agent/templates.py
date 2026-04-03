from __future__ import annotations

import re
import unicodedata
from typing import Any


HINDI_STATUS_MAP = {
    "Out for delivery": "delivery ke liye nikal chuka hai",
    "Delivered": "deliver ho chuka hai",
    "Processing": "processing mein hai",
}

HINDI_ETA_MAP = {
    "Today before 8 PM": "aaj raat 8 baje se pehle",
    "Delivered on 2026-04-01": "1 April 2026 ko deliver ho chuka hai",
    "Ships tomorrow": "kal ship hoga",
}

HINDI_SUMMARY_MAP = {
    "Blue wireless headset": "blue wireless headset",
    "Kitchen mixer": "kitchen mixer",
    "Cotton kurta": "cotton kurta",
}

DEVANAGARI_INDEPENDENT_VOWELS = {
    "\u0905": "a",
    "\u0906": "a",
    "\u0907": "i",
    "\u0908": "i",
    "\u0909": "u",
    "\u090a": "u",
    "\u090b": "ri",
    "\u090f": "e",
    "\u0910": "ai",
    "\u0913": "o",
    "\u0914": "au",
}

DEVANAGARI_CONSONANTS = {
    "\u0915": "k",
    "\u0916": "kh",
    "\u0917": "g",
    "\u0918": "gh",
    "\u0919": "ng",
    "\u091a": "ch",
    "\u091b": "chh",
    "\u091c": "j",
    "\u091d": "jh",
    "\u091e": "ny",
    "\u091f": "t",
    "\u0920": "th",
    "\u0921": "d",
    "\u0922": "dh",
    "\u0923": "n",
    "\u0924": "t",
    "\u0925": "th",
    "\u0926": "d",
    "\u0927": "dh",
    "\u0928": "n",
    "\u092a": "p",
    "\u092b": "ph",
    "\u092c": "b",
    "\u092d": "bh",
    "\u092e": "m",
    "\u092f": "y",
    "\u0930": "r",
    "\u0932": "l",
    "\u0935": "v",
    "\u0936": "sh",
    "\u0937": "sh",
    "\u0938": "s",
    "\u0939": "h",
    "\u0933": "l",
    "\u0958": "q",
    "\u0959": "kh",
    "\u095a": "gh",
    "\u095b": "z",
    "\u095c": "d",
    "\u095d": "dh",
    "\u095e": "f",
    "\u095f": "y",
}

DEVANAGARI_MATRAS = {
    "\u093e": "a",
    "\u093f": "i",
    "\u0940": "i",
    "\u0941": "u",
    "\u0942": "u",
    "\u0943": "ri",
    "\u0947": "e",
    "\u0948": "ai",
    "\u094b": "o",
    "\u094c": "au",
    "\u0945": "e",
    "\u0949": "o",
}

DEVANAGARI_SIGNS = {
    "\u0902": "n",
    "\u0901": "n",
    "\u0903": "h",
}

DEVANAGARI_DIGITS = {
    "\u0966": "0",
    "\u0967": "1",
    "\u0968": "2",
    "\u0969": "3",
    "\u096a": "4",
    "\u096b": "5",
    "\u096c": "6",
    "\u096d": "7",
    "\u096e": "8",
    "\u096f": "9",
}

DEVANAGARI_VIRAMA = "\u094d"
DEVANAGARI_NUKTA = "\u093c"


def normalize_language(language: str | None) -> str:
    if not language:
        return "en"
    lowered = language.lower()
    if lowered.startswith("hi"):
        return "hi"
    if lowered in {"hinglish", "mixed", "hi-en"}:
        return "hi"
    return "en"


def render(template_key: str, language: str = "en", **kwargs: Any) -> str:
    language = normalize_language(language)
    if language == "hi":
        kwargs = _localize_hindi_kwargs(kwargs)
    templates = HINDI_TEMPLATES if language == "hi" else ENGLISH_TEMPLATES
    template = templates[template_key]
    return template.format(**kwargs)


def _localize_hindi_kwargs(kwargs: dict[str, Any]) -> dict[str, Any]:
    localized = dict(kwargs)
    status = localized.get("status")
    eta = localized.get("eta")
    summary = localized.get("summary")

    if isinstance(status, str):
        localized["status"] = HINDI_STATUS_MAP.get(status, status)
    if isinstance(eta, str):
        localized["eta"] = HINDI_ETA_MAP.get(eta, eta)
    if isinstance(summary, str):
        localized["summary"] = HINDI_SUMMARY_MAP.get(summary, summary)

    for key, value in list(localized.items()):
        if isinstance(value, str):
            normalized_value = transliterate_devanagari_to_latin(value)
            if key == "complaint_text":
                normalized_value = normalized_value.rstrip(".!? ")
            localized[key] = normalized_value

    return localized


def transliterate_devanagari_to_latin(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    result: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]

        if ch in DEVANAGARI_DIGITS:
            result.append(DEVANAGARI_DIGITS[ch])
            i += 1
            continue

        if ch in DEVANAGARI_INDEPENDENT_VOWELS:
            result.append(DEVANAGARI_INDEPENDENT_VOWELS[ch])
            i += 1
            continue

        if ch in DEVANAGARI_CONSONANTS:
            base = DEVANAGARI_CONSONANTS[ch]
            next_char = text[i + 1] if i + 1 < len(text) else ""

            if next_char == DEVANAGARI_VIRAMA:
                result.append(base)
                i += 2
                continue
            if next_char in DEVANAGARI_MATRAS:
                result.append(base + DEVANAGARI_MATRAS[next_char])
                i += 2
                continue

            result.append(base + "a")
            i += 1
            continue

        if ch in DEVANAGARI_MATRAS:
            result.append(DEVANAGARI_MATRAS[ch])
            i += 1
            continue

        if ch in DEVANAGARI_SIGNS:
            result.append(DEVANAGARI_SIGNS[ch])
            i += 1
            continue

        if ch in {DEVANAGARI_VIRAMA, DEVANAGARI_NUKTA}:
            i += 1
            continue

        result.append(ch)
        i += 1

    output = "".join(result)
    output = " ".join(output.split())
    output = re.sub(r"([.!?]){2,}", r"\1", output)
    return output


ENGLISH_TEMPLATES = {
    "greeting": "Hello. I can help with order status or complaint registration. How can I help you today?",
    "language_menu": "Welcome to customer care. Press or say 1 for English. Hindi ke liye 2 dabaiye ya boliye.",
    "language_invalid": "Press or say 1 for English. Hindi ke liye 2 dabaiye ya boliye.",
    "ask_intent": "Please tell me if you want order status or complaint registration.",
    "ask_order_id": "Please share your order ID.",
    "order_status_found": (
        "Your order {order_id} for {summary} is currently {status}. Expected update: {eta}. Thank you for calling customer care."
    ),
    "order_status_missing": (
        "I could not find that order. Please repeat the order ID."
    ),
    "ask_complaint": "Please describe the complaint in a few words.",
    "confirm_complaint": (
        "I understood your complaint as: {complaint_text}. Should I register it now?"
    ),
    "confirm_complaint_repeat": (
        "I still have your complaint noted. Please say yes to register it, or no to describe it again."
    ),
    "complaint_registered": (
        "Your complaint has been registered successfully. Your complaint ID is {complaint_id}. Thank you for calling customer care."
    ),
    "complaint_retry": "Okay, please describe the complaint again.",
    "thanks_reply": "You are welcome. Thank you for calling customer care.",
    "escalate": "I am transferring you to a human agent.",
    "fallback": "Sorry, I did not understand that. Please say order status or complaint.",
}


HINDI_TEMPLATES = {
    "greeting": "Namaste. Main aapki order status ya complaint registration mein madad kar sakta hoon. Aaj main aapki kaise madad karun?",
    "language_menu": "Customer care mein swagat hai. English ke liye 1 dabaiye ya boliye. Hindi ke liye 2 dabaiye ya boliye.",
    "language_invalid": "Kripya English ke liye 1 aur Hindi ke liye 2 dabaiye ya boliye.",
    "ask_intent": "Kripya batayein ki aapko order status chahiye ya complaint register karni hai.",
    "ask_order_id": "Kripya apna order ID batayein.",
    "order_status_found": (
        "Aapka order {order_id}, jo {summary} ke liye hai, abhi {status}. Agla update: {eta}."
    ),
    "order_status_missing": (
        "Mujhe yeh order nahin mila. Kripya order ID dobara batayein."
    ),
    "ask_complaint": "Kripya apni complaint thode shabdon mein batayein.",
    "confirm_complaint": (
        "Maine aapki complaint yeh samjhi hai: {complaint_text}. Kya main ise abhi register kar doon?"
    ),
    "confirm_complaint_repeat": (
        "Maine aapki complaint note kar li hai. Ise register karne ke liye sirf haan boliye, ya dobara batane ke liye nahi boliye."
    ),
    "complaint_registered": (
        "Aapki complaint safalta se register ho gayi hai. Aapka complaint ID {complaint_id} hai."
    ),
    "complaint_retry": "Theek hai, kripya complaint dobara batayein.",
    "thanks_reply": "Aapka swagat hai. Customer care ko call karne ke liye dhanyavaad.",
    "escalate": "Main aapko human agent se connect kar raha hoon.",
    "fallback": "Maaf kijiye, main samajh nahin paaya. Kripya order status ya complaint bolein.",
}
