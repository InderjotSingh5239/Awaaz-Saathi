import React, { useRef, useState } from "react";
import { Send, AlertTriangle, Home, MessageCirclePlus, Sparkles, Mic, MessageSquare, Volume2 } from "lucide-react";
import MicrophoneControl from "../components/MicrophoneControl";
import ServiceCards from "../components/ServiceCards";
import ConversationTimeline from "../components/ConversationTimeline";
import ClinicQuickPicker from "../components/ClinicQuickPicker";
import {
  ClinicAppointmentCard,
  ElectricityBillCard,
  SchemeResultsCard,
} from "../components/ResultCards";
import { UI_TEXT } from "../utils/i18n";

export default function HomePage({ assistant }) {
  const {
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
    toggleMicrophone,
    handleUserText,
    repeatLastResponse,
    stopAudio,
    resetConversation,
  } = assistant;

  const [textInput, setTextInput] = useState("");
  const textInputRef = useRef(null);
  const t = UI_TEXT[language] || UI_TEXT.pa;

  const focusTextInput = () => {
    textInputRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => textInputRef.current?.focus(), 200);
  };

  const handleSubmitText = (e) => {
    e.preventDefault();
    if (!textInput.trim()) return;
    handleUserText(textInput.trim());
    setTextInput("");
  };

  const handleQuickAction = (btn) => {
    if (btn.action === "repeat") {
      repeatLastResponse();
    } else if (btn.action === "reset") {
      resetConversation();
    } else {
      handleUserText(btn.value);
    }
  };

  return (
    <main className="mx-auto max-w-5xl space-y-6 px-4 py-6 sm:px-6 sm:py-8">
      {/* Demo Mode & AI Engine Banner */}
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border border-turmeric/60 bg-turmeric/20 px-4 py-2.5 text-xs font-semibold text-charcoal sm:text-sm">
        <span>{t.demoBadge}</span>
        <span className="inline-flex items-center gap-1.5 text-forest">
          <Sparkles className="h-4 w-4" />
          {backendStatus.ok
            ? backendStatus.inference_mode === "gru_model"
              ? "AI Engine: PyTorch GRU Active"
              : "AI Engine: Local Fallback Active"
            : "Backend Offline — Start FastAPI on :8000"}
        </span>
      </div>

      {/* Friendly Error / Recovery Banner (Preserves Conversation State) */}
      {errorBanner && (
        <div
          role="alert"
          className="rounded-2xl border border-terracotta/40 bg-peach p-4 text-sm font-semibold text-terracotta-dark sm:text-base"
        >
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-start gap-2.5">
              <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0" />
              <span>{errorBanner}</span>
            </div>
            <button
              type="button"
              onClick={() => setErrorBanner(null)}
              className="min-h-[36px] rounded-xl px-3 py-1 text-xs font-bold underline hover:bg-white/50"
            >
              Dismiss
            </button>
          </div>
          <div className="mt-3 flex flex-wrap gap-2 pl-7">
            <button
              type="button"
              onClick={focusTextInput}
              className="min-h-[38px] rounded-xl bg-terracotta px-3.5 py-1.5 text-xs font-bold text-white transition hover:bg-terracotta-dark active:scale-95 sm:text-sm"
            >
              Type instead
            </button>
            {language !== "hi" && (
              <button
                type="button"
                onClick={() => changeLanguage("hi")}
                className="min-h-[38px] rounded-xl border border-forest/30 bg-white px-3.5 py-1.5 text-xs font-bold text-forest transition hover:bg-sage/20 active:scale-95 sm:text-sm"
              >
                Switch to Hindi (hi-IN)
              </button>
            )}
            {language !== "en" && (
              <button
                type="button"
                onClick={() => changeLanguage("en")}
                className="min-h-[38px] rounded-xl border border-forest/30 bg-white px-3.5 py-1.5 text-xs font-bold text-forest transition hover:bg-sage/20 active:scale-95 sm:text-sm"
              >
                Switch to English (en-IN)
              </button>
            )}
          </div>
        </div>
      )}

      {/* Hero Microphone Control */}
      <MicrophoneControl
        language={language}
        statusKey={statusKey}
        isListening={isListening}
        isSpeaking={isSpeaking}
        interimText={interimText}
        lastUserText={lastUserText}
        speechConfidence={speechConfidence}
        onToggleMic={toggleMicrophone}
        onRepeat={repeatLastResponse}
        onStopSpeaking={stopAudio}
      />

      {/* Friendly Inline 3-Step Onboarding Strip */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        {[
          { icon: Mic, label: "1. Tap the mic", sub: "Press once to start" },
          { icon: MessageSquare, label: "2. Speak naturally", sub: "Punjabi, Hindi, or English" },
          { icon: Volume2, label: "3. Listen & confirm", sub: "Voice + large clear text" },
        ].map((step) => {
          const Icon = step.icon;
          return (
            <div
              key={step.label}
              className="flex items-center gap-3 rounded-2xl border border-charcoal/10 bg-white/85 px-4 py-3 shadow-sm"
            >
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-peach/70 text-terracotta">
                <Icon className="h-5 w-5" />
              </div>
              <div>
                <p className="text-sm font-bold text-charcoal">{step.label}</p>
                <p className="text-xs text-charcoal/70">{step.sub}</p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Quick Voice Suggestions */}
      <div className="flex flex-wrap items-center justify-center gap-2">
        <span className="text-sm font-bold text-charcoal/70">{t.suggestionsTitle}</span>
        {t.suggestions.map((sug) => (
          <button
            key={sug}
            type="button"
            onClick={() => handleUserText(sug)}
            className="min-h-[40px] rounded-full border border-charcoal/15 bg-white px-4 py-1.5 text-sm font-semibold text-charcoal shadow-sm transition hover:border-terracotta hover:bg-peach/50 active:scale-95"
          >
            “{sug}”
          </button>
        ))}
      </div>

      {/* Structured Service Result Card (when available) */}
      {activeResult?.type === "electricity_bill" && (
        <ElectricityBillCard bill={activeResult.bill} />
      )}
      {activeResult?.type === "government_schemes" && (
        <SchemeResultsCard schemes={activeResult.schemes} />
      )}
      {activeResult?.type === "clinic_appointment" && (
        <ClinicAppointmentCard appointment={activeResult.appointment} />
      )}

      {/* Interactive Date/Time Picker during Clinic Booking */}
      <ClinicQuickPicker
        activeService={activeService}
        activeStep={activeStep}
        onSelectValue={(val) => handleUserText(val)}
      />

      {/* Conversation Timeline */}
      <ConversationTimeline
        messages={messages}
        statusKey={statusKey}
        onQuickAction={handleQuickAction}
      />

      {/* Accessible Text Fallback + Navigation Actions */}
      <div className="rounded-3xl border border-charcoal/10 bg-white p-4 shadow-card sm:p-5">
        <form onSubmit={handleSubmitText} className="flex flex-col gap-3 sm:flex-row">
          <input
            ref={textInputRef}
            type="text"
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder={t.textPlaceholder}
            aria-label="Text input fallback"
            className="min-h-[52px] flex-1 rounded-2xl border border-charcoal/20 bg-ivory px-4 py-3.5 text-base font-medium text-charcoal placeholder:text-charcoal/50 focus:border-terracotta focus:outline-none focus:ring-2 focus:ring-turmeric"
          />
          <button
            type="submit"
            className="inline-flex min-h-[52px] items-center justify-center gap-2 rounded-2xl bg-terracotta px-7 py-3.5 text-base font-bold text-white shadow-sm transition hover:bg-terracotta-dark focus:outline-none focus-visible:ring-4 focus-visible:ring-turmeric active:scale-95"
          >
            <Send className="h-4 w-4" />
            <span>{t.sendBtn}</span>
          </button>
        </form>

        <div className="mt-3.5 flex flex-wrap items-center justify-between gap-2 border-t border-charcoal/10 pt-3.5">
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={resetConversation}
              className="inline-flex min-h-[42px] items-center gap-1.5 rounded-2xl border border-charcoal/15 bg-ivory px-4 py-2 text-sm font-bold text-charcoal transition hover:bg-peach/60 active:scale-95"
            >
              <MessageCirclePlus className="h-4 w-4 text-terracotta" />
              <span>{t.askAnotherBtn}</span>
            </button>
            <button
              type="button"
              onClick={resetConversation}
              className="inline-flex min-h-[42px] items-center gap-1.5 rounded-2xl border border-charcoal/15 bg-ivory px-4 py-2 text-sm font-bold text-charcoal transition hover:bg-peach/60 active:scale-95"
            >
              <Home className="h-4 w-4 text-forest" />
              <span>{t.returnHomeBtn}</span>
            </button>
          </div>
          <span className="text-xs font-medium text-charcoal/60">
            Voice or text — both work seamlessly.
          </span>
        </div>
      </div>

      {/* Three Main Interactive Service Cards */}
      <ServiceCards language={language} onSelectService={(prompt) => handleUserText(prompt)} />
    </main>
  );
}
