import { useCallback, useEffect, useRef, useState } from "react";
import { checkBackendHealth, sendConversationMessage } from "../services/api";
import {
  abortActiveRecognition,
  createSpeechRecognizer,
  isSpeechRecognitionSupported,
} from "../services/speechRecognition";
import { isSpeechSynthesisSupported, speakText, stopSpeaking } from "../services/speechSynthesis";
import { UI_TEXT } from "../utils/i18n";

function generateSessionId() {
  return `awaaz-${Math.random().toString(36).slice(2, 10)}`;
}

function maskSensitiveNumbers(text) {
  return text.replace(/\b\d{10}\b/g, "******7890");
}

export function useVoiceAssistant() {
  const [language, setLanguage] = useState("pa");
  const [sessionId] = useState(generateSessionId);
  const [statusKey, setStatusKey] = useState("ready");
  const [interimText, setInterimText] = useState("");
  const [lastUserText, setLastUserText] = useState("");
  const [speechConfidence, setSpeechConfidence] = useState(null);
  const [activeService, setActiveService] = useState(null);
  const [activeStep, setActiveStep] = useState(null);
  const [errorBanner, setErrorBanner] = useState(null);
  const [backendStatus, setBackendStatus] = useState({ ok: true, inference_mode: "gru_model" });
  const [messages, setMessages] = useState([
    {
      id: "welcome-1",
      sender: "assistant",
      text: UI_TEXT.pa.greeting + " " + UI_TEXT.pa.subGreeting,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      quickActions: UI_TEXT.pa.services.map((s) => ({
        label: s.title,
        value: s.prompt,
        action: "send_text",
        variant: "secondary",
      })),
    },
  ]);
  const [activeResult, setActiveResult] = useState(null);
  const [lastAssistantReply, setLastAssistantReply] = useState(
    UI_TEXT.pa.greeting + " " + UI_TEXT.pa.subGreeting
  );
  const [history, setHistory] = useState([]);

  const recognizerRef = useRef(null);
  const isListening = statusKey === "listening";
  const isSpeaking = statusKey === "speaking";

  useEffect(() => {
    checkBackendHealth().then((info) => {
      setBackendStatus(info);
    });
    return () => {
      abortActiveRecognition();
      stopSpeaking();
    };
  }, []);

  const speakAssistantReply = useCallback((text, langToUse) => {
    if (!isSpeechSynthesisSupported()) return;
    speakText(text, langToUse, {
      onStart: () => setStatusKey("speaking"),
      onEnd: () => setStatusKey("ready"),
      onError: () => setStatusKey("ready"),
    });
  }, []);

  const handleUserText = useCallback(
    async (rawText, action = null) => {
      const trimmed = (rawText || "").trim();
      if (!trimmed && !action) return;

      setErrorBanner(null);
      abortActiveRecognition();
      stopSpeaking();

      if (!action) {
        setLastUserText(trimmed);
        setMessages((prev) => [
          ...prev,
          {
            id: `u-${Date.now()}`,
            sender: "user",
            text: trimmed,
            timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          },
        ]);
      }

      setStatusKey("understanding");
      try {
        setStatusKey("preparing");
        const res = await sendConversationMessage({
          sessionId,
          text: trimmed || action,
          language,
          action,
        });

        if (res.language && res.language !== language) {
          setLanguage(res.language);
        }

        const assistantMsg = {
          id: `a-${Date.now()}`,
          sender: "assistant",
          text: res.reply_text,
          intent: res.intent,
          confidence: res.confidence,
          inferenceSource: res.inference_source,
          activeService: res.active_service,
          step: res.step,
          quickActions: res.quick_actions || [],
          structuredData: res.structured_data || null,
          timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        };

        setMessages((prev) => [...prev, assistantMsg]);
        setLastAssistantReply(res.reply_text);
        setActiveService(res.active_service || null);
        setActiveStep(res.step || null);

        if (res.structured_data) {
          setActiveResult(res.structured_data);
        } else if (action === "reset") {
          setActiveResult(null);
        }

        if (res.step === "completed") {
          setHistory((prev) => [
            {
              id: `hist-${Date.now()}`,
              service: res.intent,
              summary: maskSensitiveNumbers(res.reply_text),
              time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
              isDemo: true,
            },
            ...prev.slice(0, 14),
          ]);
        }

        speakAssistantReply(res.reply_text, res.language || language);
      } catch {
        setStatusKey("error");
        setErrorBanner(
          "Backend server nal connection nahi ho sakya. Kirpa karke check karo ki FastAPI server chal reha hai."
        );
      }
    },
    [language, sessionId, speakAssistantReply]
  );

  const toggleMicrophone = useCallback(() => {
    if (isListening) {
      recognizerRef.current?.stop();
      setStatusKey("ready");
      setInterimText("");
      return;
    }

    stopSpeaking();
    setErrorBanner(null);
    setSpeechConfidence(null);

    if (!isSpeechRecognitionSupported()) {
      setStatusKey("error");
      setErrorBanner(
        "Is browser vich Web Speech Recognition support nahi hai. Kirpa karke neeche text box use karo ya Chrome/Edge kholo."
      );
      return;
    }

    const recognizer = createSpeechRecognizer({
      language,
      onStart: () => {
        setStatusKey("listening");
        setInterimText("");
      },
      onInterim: (txt) => setInterimText(txt),
      onResult: (finalTxt, conf) => {
        setInterimText("");
        setSpeechConfidence(conf);
        handleUserText(finalTxt);
      },
      onLowConfidence: (heardTxt, conf) => {
        setInterimText("");
        setSpeechConfidence(conf);
        setLastUserText(heardTxt);
        setStatusKey("error");
        setErrorBanner(
          `Mainu "${heardTxt}" saaf nahi suni (${Math.round(conf * 100)}% confidence). Kirpa karke dubara bolo, hor bhasha chuno, ya neeche type karo.`
        );
      },
      onError: (_code, msg) => {
        setInterimText("");
        setStatusKey("error");
        setErrorBanner(msg);
      },
      onEnd: () => {
        setStatusKey((curr) => (curr === "listening" ? "ready" : curr));
      },
    });

    recognizerRef.current = recognizer;
    recognizer.start();
  }, [handleUserText, isListening, language]);

  const repeatLastResponse = useCallback(() => {
    if (!lastAssistantReply) return;
    speakAssistantReply(lastAssistantReply, language);
  }, [language, lastAssistantReply, speakAssistantReply]);

  const stopAudio = useCallback(() => {
    stopSpeaking();
    setStatusKey("ready");
  }, []);

  const resetConversation = useCallback(() => {
    abortActiveRecognition();
    stopSpeaking();
    setActiveResult(null);
    setLastUserText("");
    setSpeechConfidence(null);
    setActiveService(null);
    setActiveStep(null);
    handleUserText("reset", "reset");
  }, [handleUserText]);

  const changeLanguage = useCallback((newLang) => {
    abortActiveRecognition();
    stopSpeaking();
    setLanguage(newLang);
    setErrorBanner(null);
    setStatusKey("ready");
  }, []);

  return {
    language,
    changeLanguage,
    statusKey,
    isListening,
    isSpeaking,
    interimText,
    lastUserText,
    speechConfidence,
    activeService,
    activeStep,
    errorBanner,
    setErrorBanner,
    backendStatus,
    messages,
    activeResult,
    history,
    toggleMicrophone,
    handleUserText,
    repeatLastResponse,
    stopAudio,
    resetConversation,
  };
}
