"""
Multilingual NLP Preprocessor for Awaaz Saathi.
Handles Punjabi (Romanized & Gurmukhi), Hindi (Romanized & Devanagari),
English, and code-mixed utterances.
"""

import re
import unicodedata
from typing import Dict, List, Tuple

# Filler / stop words across Punjabi, Hindi, and English
FILLER_WORDS = {
    "ji", "please", "kirpa", "kripa", "karke", "bhai", "yaar", "acha",
    "haanji", "theek", "hai", "hain", "ho", "si", "tha", "thi",
    "mujhe", "main", "mainu", "mera", "mere", "meri", "apna", "apne", "apni",
    "tuhada", "tuhadi", "tuhade", "tusi", "aap", "tum", "hamara",
    "da", "de", "di", "nu", "vich", "ch", "te", "ne", "layi", "lai",
    "ka", "ke", "ki", "ko", "mein", "se", "par", "pe", "liye",
    "karna", "karni", "karne", "karo", "kar", "karaan", "chahida", "chahidi",
    "chahiye", "chahta", "chahti", "hoga", "hogi", "sakta", "sakti",
    "baare", "bare", "batao", "bataiye", "dasso", "dassiye", "dass",
    "i", "my", "me", "to", "for", "the", "a", "an", "is", "are", "am",
    "want", "need", "would", "like", "can", "you", "please", "tell", "about",
    "do", "does", "what", "which", "how", "have", "has", "in", "on", "at",
    "ਮੈਨੂੰ", "ਮੇਰਾ", "ਮੇਰੀ", "ਅਪਣਾ", "ਦਾ", "ਦੇ", "ਦੀ", "ਨੂੰ", "ਵਿੱਚ", "ਹੈ", "ਜੀ", "ਕਰਨਾ", "ਕਰੋ", "ਦੱਸੋ",
    "मुझे", "मेरा", "मेरी", "अपना", "का", "के", "की", "को", "में", "है", "जी", "करना", "करो", "बताओ",
}

# Canonical multilingual vocabulary mapping -> normalized English-anchor concepts
VOCAB_MAP: Dict[str, str] = {
    # Electricity bill
    "bijli": "electricity",
    "bijlee": "electricity",
    "bijali": "electricity",
    "light": "electricity",
    "power": "electricity",
    "current": "electricity",
    "electricity": "electricity",
    "pspcl": "electricity",
    "meter": "electricity",
    "ਬਿਜਲੀ": "electricity",
    "बिजली": "electricity",
    "bill": "bill",
    "bil": "bill",
    "bakaya": "bill",
    "khata": "account",
    "account": "account",
    "amount": "amount",
    "paisa": "amount",
    "paise": "amount",
    "rupaye": "amount",
    "due": "due",
    "last": "last",
    "date": "date",
    "tarikh": "date",
    "check": "check",
    "dekhna": "check",
    "vekhna": "check",
    "dekho": "check",
    "vekho": "check",
    "pata": "check",
    "जांच": "check",
    "चैक": "check",
    "बिल": "bill",
    "ਬਿੱਲ": "bill",

    # Government scheme
    "sarkari": "government",
    "sarkar": "government",
    "government": "government",
    "govt": "government",
    "ਸਰਕਾਰੀ": "government",
    "सरकारी": "government",
    "yojana": "scheme",
    "yojanavan": "scheme",
    "yojna": "scheme",
    "yojnaye": "scheme",
    "scheme": "scheme",
    "schemes": "scheme",
    "sahayata": "assistance",
    "madad": "assistance",
    "benefit": "scheme",
    "benefits": "scheme",
    "subsidy": "scheme",
    "scholarship": "scholarship",
    "pension": "scheme",
    "loan": "scheme",
    "kisan": "farmer",
    "kisaan": "farmer",
    "farmer": "farmer",
    "student": "student",
    "vidyarthi": "student",
    "dukandar": "shopkeeper",
    "shopkeeper": "shopkeeper",
    "mahila": "women",
    "women": "women",
    "ghar": "housing",
    "awas": "housing",
    "housing": "housing",
    "ਯੋਜਨਾ": "scheme",
    "योजना": "scheme",

    # Clinic appointment
    "clinic": "clinic",
    "hospital": "clinic",
    "dawakhana": "clinic",
    "aspatal": "clinic",
    "doctor": "doctor",
    "daktar": "doctor",
    "dawai": "clinic",
    "health": "clinic",
    "sehat": "clinic",
    "checkup": "clinic",
    "ਕਲੀਨਿਕ": "clinic",
    "हस्पताल": "clinic",
    "डॉक्टर": "doctor",
    "appointment": "appointment",
    "appoint": "appointment",
    "booking": "appointment",
    "book": "book",
    "lena": "book",
    "leni": "book",
    "milna": "book",
    "samay": "time",
    "time": "time",
    "slot": "appointment",
    "number": "number",
    "parchi": "appointment",

    # Repeat response
    "dubara": "repeat",
    "dobara": "repeat",
    "phir": "repeat",
    "fir": "repeat",
    "repeat": "repeat",
    "again": "repeat",
    "suno": "listen",
    "sunao": "repeat",
    "boliye": "repeat",
    "bolo": "repeat",
    "samajh": "understand",
    "ਦੁਬਾਰਾ": "repeat",
    "दोबारा": "repeat",

    # Change language
    "bhasha": "language",
    "zaban": "language",
    "language": "language",
    "boli": "language",
    "badlo": "change",
    "badalna": "change",
    "change": "change",
    "switch": "change",
    "punjabi": "punjabi",
    "hindi": "hindi",
    "english": "english",
    "angrezi": "english",
    "ਭਾਸ਼ਾ": "language",
    "भाषा": "language",

    # Greeting
    "sat": "greeting",
    "sri": "greeting",
    "akal": "greeting",
    "namaste": "greeting",
    "namaskar": "greeting",
    "hello": "greeting",
    "hi": "greeting",
    "hey": "greeting",
    "adaab": "greeting",
    "salaam": "greeting",
    "ram": "greeting",
    "kiddan": "greeting",
    "kaise": "greeting",
    "morning": "greeting",
    "ਸਤਿ": "greeting",
    "नमस्ते": "greeting",
}

PUNJABI_MARKERS = {
    "tuhada", "tuhadi", "tuhade", "tusi", "mainu", "dasso", "dassiye",
    "karaan", "vekhna", "vekho", "yojanavan", "vich", "layi", "da", "de",
    "di", "nu", "chahidi", "chahida", "kiddan", "sat", "sri", "akal", "dubara",
}

HINDI_MARKERS = {
    "mujhe", "aapka", "batao", "bataiye", "chahiye", "chahta", "kijiye",
    "mein", "ko", "ka", "ke", "ki", "yojana", "dobara", "namaste", "kripa",
}


def detect_language(text: str) -> str:
    """Detect primary language ('pa', 'hi', 'en', or 'mixed') from text."""
    if not text:
        return "pa"

    # Script check first
    if re.search(r"[\u0A00-\u0A7F]", text):  # Gurmukhi
        return "pa"
    if re.search(r"[\u0900-\u097F]", text):  # Devanagari
        return "hi"

    tokens = set(re.findall(r"[a-z]+", text.lower()))
    pa_hits = len(tokens & PUNJABI_MARKERS)
    hi_hits = len(tokens & HINDI_MARKERS)

    if pa_hits > 0 and hi_hits > 0:
        return "pa" if pa_hits >= hi_hits else "hi"
    if pa_hits > 0:
        return "pa"
    if hi_hits > 0:
        return "hi"
    return "en"


def clean_text(text: str) -> str:
    """Normalize unicode, lowercase, and strip punctuation except digits/letters."""
    text = unicodedata.normalize("NFC", text or "").strip().lower()
    # Keep ASCII letters, digits, Gurmukhi, Devanagari, and spaces
    text = re.sub(r"[^\w\s\u0A00-\u0A7F\u0900-\u097F]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def preprocess_utterance(text: str) -> Tuple[List[str], str, str]:
    """
    Preprocess a multilingual utterance.

    Returns:
        tokens: List of canonical tokens for the GRU model.
        normalized_text: Space-joined canonical representation (e.g. "check electricity bill").
        detected_lang: Detected language code ('pa', 'hi', 'en').
    """
    detected_lang = detect_language(text)
    cleaned = clean_text(text)
    raw_tokens = cleaned.split()

    canonical_tokens: List[str] = []
    for tok in raw_tokens:
        # Map known multilingual words to canonical concepts first
        if tok in VOCAB_MAP:
            mapped = VOCAB_MAP[tok]
            # Avoid consecutive duplicate canonical tokens (e.g. "sat sri akal" -> "greeting")
            if not canonical_tokens or canonical_tokens[-1] != mapped:
                canonical_tokens.append(mapped)
        elif tok in FILLER_WORDS:
            continue
        elif tok.isdigit():
            # Preserve numeric token marker
            canonical_tokens.append("<num>")
        else:
            canonical_tokens.append(tok)

    # Reorder common action-object patterns if needed or keep sequence order
    # Put action words like 'check'/'book'/'change' in sequence cleanly
    if not canonical_tokens:
        canonical_tokens = raw_tokens if raw_tokens else ["<unk>"]

    normalized_text = " ".join(canonical_tokens)
    return canonical_tokens, normalized_text, detected_lang
