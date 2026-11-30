/**
 * SpeechSynthesis API wrapper for Awaaz Saathi.
 * Guarantees only one speech synthesis response is active at a time.
 */

import { abortActiveRecognition } from "./speechRecognition";

const LANG_PREFERENCES = {
  pa: ["pa-IN", "pa", "hi-IN", "en-IN"],
  hi: ["hi-IN", "hi", "en-IN"],
  en: ["en-IN", "en-GB", "en-US", "en"],
};

let currentUtterance = null;

export function isSpeechSynthesisSupported() {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

export function stopSpeaking() {
  currentUtterance = null;
  if (isSpeechSynthesisSupported()) {
    window.speechSynthesis.cancel();
  }
}

function selectBestVoice(language) {
  if (!isSpeechSynthesisSupported()) return null;
  const voices = window.speechSynthesis.getVoices();
  if (!voices || voices.length === 0) return null;

  const prefs = LANG_PREFERENCES[language] || LANG_PREFERENCES.pa;
  for (const pref of prefs) {
    const match = voices.find((v) => v.lang.toLowerCase().startsWith(pref.toLowerCase()));
    if (match) return match;
  }
  return voices[0] || null;
}

export function speakText(text, language = "pa", { onStart, onEnd, onError } = {}) {
  if (!isSpeechSynthesisSupported() || !text) {
    onError?.("Text-to-speech is unavailable in this browser. Please read the response on screen.");
    onEnd?.();
    return;
  }

  // Never overlap recognition and synthesis, and never overlap two TTS responses
  abortActiveRecognition();
  window.speechSynthesis.cancel();

  const utterance = new SpeechSynthesisUtterance(text);
  currentUtterance = utterance;

  const voice = selectBestVoice(language);
  if (voice) {
    utterance.voice = voice;
    utterance.lang = voice.lang;
  } else {
    utterance.lang = language === "hi" ? "hi-IN" : language === "en" ? "en-IN" : "pa-IN";
  }

  utterance.rate = 0.96;
  utterance.pitch = 1.0;

  utterance.onstart = () => {
    if (currentUtterance === utterance) {
      onStart?.();
    }
  };
  utterance.onend = () => {
    if (currentUtterance === utterance) {
      currentUtterance = null;
      onEnd?.();
    }
  };
  utterance.onerror = () => {
    if (currentUtterance === utterance) {
      currentUtterance = null;
      onError?.("Speech playback could not start. Please read the text response.");
      onEnd?.();
    }
  };

  window.speechSynthesis.speak(utterance);
}
