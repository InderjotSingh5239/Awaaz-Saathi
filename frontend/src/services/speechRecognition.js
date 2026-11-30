/**
 * Web Speech API (SpeechRecognition) service for Awaaz Saathi.
 * - Enforces a single active recognition session at a time.
 * - Supports pa-IN, hi-IN, en-IN (note: pa-IN support varies by browser/OS).
 * - Captures recognition confidence when provided by the browser.
 * - Preserves conversation state on error and offers simple recovery guidance.
 */

const LANG_MAP = {
  pa: "pa-IN",
  hi: "hi-IN",
  en: "en-IN",
};

let activeInstance = null;

export function isSpeechRecognitionSupported() {
  return Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
}

export function abortActiveRecognition() {
  if (activeInstance) {
    try {
      activeInstance.abort();
    } catch {
      // ignore
    }
    activeInstance = null;
  }
}

export function createSpeechRecognizer({
  language = "pa",
  onStart,
  onInterim,
  onResult,
  onLowConfidence,
  onError,
  onEnd,
}) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    return {
      supported: false,
      start: () =>
        onError?.(
          "unsupported",
          "Browser speech recognition is not supported here. Please type your request below or try Chrome/Edge."
        ),
      stop: () => { },
    };
  }

  // Ensure only one speech recognition session is active at a time
  abortActiveRecognition();

  const recognition = new SpeechRecognition();
  recognition.lang = LANG_MAP[language] || "pa-IN";
  recognition.interimResults = true;
  recognition.maxAlternatives = 1;
  recognition.continuous = false;

  activeInstance = recognition;
  let finished = false;
  let timeoutId = null;

  recognition.onstart = () => {
    finished = false;
    onStart?.();
    timeoutId = setTimeout(() => {
      try {
        recognition.stop();
      } catch {
        // ignore
      }
    }, 12000);
  };

  recognition.onresult = (event) => {
    let interimTranscript = "";
    let finalTranscript = "";
    let finalConfidence = null;

    for (let i = event.resultIndex; i < event.results.length; i++) {
      const res = event.results[i];
      if (res.isFinal) {
        finalTranscript += res[0].transcript;
        if (typeof res[0].confidence === "number" && res[0].confidence > 0) {
          finalConfidence = res[0].confidence;
        }
      } else {
        interimTranscript += res[0].transcript;
      }
    }

    if (interimTranscript) {
      onInterim?.(interimTranscript.trim());
    }

    if (finalTranscript) {
      finished = true;
      clearTimeout(timeoutId);
      const cleaned = finalTranscript.trim();

      // Uncertainty handling when browser reports low ASR confidence (< 0.45)
      if (finalConfidence !== null && finalConfidence < 0.45) {
        onLowConfidence?.(cleaned, finalConfidence);
        return;
      }
      onResult?.(cleaned, finalConfidence);
    }
  };

  recognition.onerror = (event) => {
    clearTimeout(timeoutId);
    finished = true;
    if (activeInstance === recognition) {
      activeInstance = null;
    }
    const code = event.error;
    if (code === "not-allowed" || code === "service-not-allowed") {
      onError?.(
        "permission_denied",
        "Microphone permission is blocked. Please allow mic access in your browser, or type your message below."
      );
    } else if (code === "no-speech") {
      onError?.(
        "no_speech",
        "Koi awaaz nahi suni. Kirpa karke dubara bolo, ya neeche type karo."
      );
    } else if (code === "audio-capture") {
      onError?.(
        "audio_capture",
        "Microphone device nahi milya. Kirpa karke neeche text box use karo."
      );
    } else if (code === "language-not-supported") {
      onError?.(
        "lang_fallback",
        "Punjabi (pa-IN) voice recognition is not supported in this browser. You can switch to Hindi (hi-IN), English (en-IN), or type below."
      );
    } else if (code === "aborted") {
      onEnd?.();
    } else {
      onError?.(
        "recognition_error",
        "Maaf karo ji, awaaz saaf nahi suni. Dubara bolo, hor bhasha chuno, ya type karo."
      );
    }
  };

  recognition.onend = () => {
    clearTimeout(timeoutId);
    if (activeInstance === recognition) {
      activeInstance = null;
    }
    if (!finished) {
      onEnd?.();
    } else {
      onEnd?.();
    }
  };

  return {
    supported: true,
    start: () => {
      try {
        recognition.start();
      } catch {
        activeInstance = null;
        onError?.("start_failed", "Could not start microphone. Please try again or type below.");
      }
    },
    stop: () => {
      clearTimeout(timeoutId);
      try {
        recognition.stop();
      } catch {
        // ignore
      }
    },
  };
}
