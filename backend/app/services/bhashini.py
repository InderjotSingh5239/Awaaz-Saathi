"""
Bhashini integration service module.
Provides thin wrappers around Bhashini APIs for ASR, translation, and TTS.
In demo mode most functions raise NotImplementedError with a clear message.
"""

import os
import httpx
from typing import Tuple, Optional

# Load credentials from environment
_BHASHINI_API_KEY = os.getenv("BHASHINI_API_KEY")
_BHASHINI_ENDPOINT = os.getenv("BHASHINI_ENDPOINT")

if not _BHASHINI_API_KEY or not _BHASHINI_ENDPOINT:
    # Defer raising until a function is called, to allow server start without credentials (demo mode).
    _CREDENTIALS_MISSING = True
else:
    _CREDENTIALS_MISSING = False


def _ensure_credentials():
    """Internal helper to ensure Bhashini credentials are available.
    Raises RuntimeError with guidance if missing.
    """
    if _CREDENTIALS_MISSING:
        raise RuntimeError(
            "Bhashini integration requires BHASHINI_API_KEY and BHASHINI_ENDPOINT environment variables. "
            "Set them in .env and restart the server."
        )


def asr(audio_bytes: bytes, language_code: str = "pa") -> Tuple[str, float]:
    """Speech‑to‑text using Bhashini.
    Returns a tuple (transcript, confidence).
    In demo mode (missing credentials) raises NotImplementedError.
    """
    _ensure_credentials()
    # Bhashini expects multipart/form-data with audio file and language.
    files = {"audio": ("audio.wav", audio_bytes, "audio/wav")}
    data = {"language": language_code}
    try:
        resp = httpx.post(f"{_BHASHINI_ENDPOINT}/asr", files=files, data=data, headers={"x-api-key": _BHASHINI_API_KEY}, timeout=30)
        resp.raise_for_status()
        result = resp.json()
        transcript = result.get("transcript", "")
        confidence = float(result.get("confidence", 0.0))
        return transcript, confidence
    except Exception as e:
        raise RuntimeError(f"Bhashini ASR request failed: {e}")


def translate(text: str, source_lang: str = "pa", target_lang: str = "en") -> str:
    """Translate text via Bhashini.
    Returns translated text. Raises if credentials missing.
    """
    _ensure_credentials()
    payload = {
        "q": text,
        "source": source_lang,
        "target": target_lang,
    }
    try:
        resp = httpx.post(
            f"{_BHASHINI_ENDPOINT}/translate",
            json=payload,
            headers={"x-api-key": _BHASHINI_API_KEY},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json().get("translatedText", "")
    except Exception as e:
        raise RuntimeError(f"Bhashini translation request failed: {e}")


def tts(text: str, language_code: str = "pa") -> bytes:
    """Text‑to‑speech via Bhashini.
    Returns raw audio bytes (e.g., MP3). In demo mode raises NotImplementedError.
    """
    _ensure_credentials()
    payload = {"text": text, "language": language_code}
    try:
        resp = httpx.post(
            f"{_BHASHINI_ENDPOINT}/tts",
            json=payload,
            headers={"x-api-key": _BHASHINI_API_KEY},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.content
    except Exception as e:
        raise RuntimeError(f"Bhashini TTS request failed: {e}")
