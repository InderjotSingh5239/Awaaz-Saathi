import React from "react";
import { Mic, MicOff, Volume2, RotateCcw, Square, Loader2 } from "lucide-react";
import { UI_TEXT } from "../utils/i18n";

export default function MicrophoneControl({
  language,
  statusKey,
  isListening,
  isSpeaking,
  interimText,
  lastUserText,
  speechConfidence,
  onToggleMic,
  onRepeat,
  onStopSpeaking,
}) {
  const t = UI_TEXT[language] || UI_TEXT.pa;
  const statusLabel = t.status[statusKey] || t.status.ready;

  const isProcessing = statusKey === "understanding" || statusKey === "preparing";
  const isError = statusKey === "error";

  const displayedTranscript = interimText || (isListening || isProcessing ? lastUserText : "");

  return (
    <section className="relative overflow-hidden rounded-3xl border border-charcoal/10 bg-white px-5 py-7 shadow-soft sm:px-10 sm:py-9">
      {/* Subtle warm radial backdrop */}
      <div
        className="pointer-events-none absolute -top-24 left-1/2 h-64 w-64 -translate-x-1/2 rounded-full bg-peach/45 blur-3xl"
        aria-hidden="true"
      />

      <div className="relative flex flex-col items-center">
        {/* Regional Welcome Pill */}
        <span className="mb-3 inline-flex items-center gap-2 rounded-full border border-turmeric/60 bg-turmeric/20 px-4 py-1 text-xs font-bold uppercase tracking-wider text-charcoal">
          <span className="h-2 w-2 rounded-full bg-terracotta" />
          Punjabi • Hindi • English Voice Companion
        </span>

        {/* Main Greeting */}
        <h1 className="text-center font-display text-2xl font-bold tracking-tight text-charcoal sm:text-4xl">
          {t.greeting}
        </h1>
        <p className="mt-2 max-w-xl text-center text-lg font-medium text-charcoal/75 sm:text-xl">
          {t.subGreeting}
        </p>

        {/* Large Animated Circular Microphone Button */}
        <div className="relative my-8 flex items-center justify-center">
          {isListening && (
            <>
              <span className="mic-pulse-ring absolute h-36 w-36 rounded-full bg-terracotta/25" />
              <span className="mic-pulse-ring-delayed absolute h-36 w-36 rounded-full bg-turmeric/40" />
            </>
          )}
          {isProcessing && (
            <span className="mic-pulse-ring absolute h-36 w-36 rounded-full bg-turmeric/35" />
          )}
          {isSpeaking && (
            <span className="mic-pulse-ring absolute h-36 w-36 rounded-full bg-sage/35" />
          )}

          <button
            type="button"
            onClick={onToggleMic}
            aria-label={isListening ? t.micTapStop : t.micTapStart}
            className={`relative z-10 flex h-32 w-32 flex-col items-center justify-center rounded-full border-4 transition-all duration-200 focus:outline-none focus-visible:ring-4 focus-visible:ring-turmeric/70 active:scale-95 sm:h-36 sm:w-36 ${isListening
              ? "scale-105 border-turmeric bg-terracotta-dark text-white shadow-xl"
              : isProcessing
                ? "border-turmeric bg-turmeric/30 text-charcoal shadow-lg"
                : isSpeaking
                  ? "border-sage bg-forest text-white shadow-xl"
                  : "border-peach bg-terracotta text-white shadow-lg hover:scale-105 hover:bg-terracotta-dark"
              }`}
          >
            {isListening ? (
              <div className="flex flex-col items-center gap-1.5">
                <MicOff className="h-9 w-9 sm:h-10 sm:w-10" />
                {/* Live Listening Waveform */}
                <div className="flex h-5 items-center gap-1" aria-hidden="true">
                  <span className="listen-bar h-3 w-1 rounded-full bg-turmeric" />
                  <span className="listen-bar h-5 w-1 rounded-full bg-white" style={{ animationDelay: "0.12s" }} />
                  <span className="listen-bar h-4 w-1 rounded-full bg-turmeric" style={{ animationDelay: "0.24s" }} />
                  <span className="listen-bar h-5 w-1 rounded-full bg-white" style={{ animationDelay: "0.36s" }} />
                  <span className="listen-bar h-3 w-1 rounded-full bg-turmeric" style={{ animationDelay: "0.48s" }} />
                </div>
              </div>
            ) : isProcessing ? (
              <Loader2 className="h-12 w-12 animate-spin text-terracotta-dark" />
            ) : isSpeaking ? (
              <div className="flex h-12 items-center gap-1.5" aria-hidden="true">
                <span className="speak-bar h-6 w-2 rounded-full bg-white" />
                <span className="speak-bar h-11 w-2 rounded-full bg-turmeric" style={{ animationDelay: "0.15s" }} />
                <span className="speak-bar h-7 w-2 rounded-full bg-white" style={{ animationDelay: "0.3s" }} />
                <span className="speak-bar h-10 w-2 rounded-full bg-turmeric" style={{ animationDelay: "0.45s" }} />
                <span className="speak-bar h-5 w-2 rounded-full bg-white" style={{ animationDelay: "0.6s" }} />
              </div>
            ) : (
              <Mic className="h-12 w-12 sm:h-14 sm:w-14" />
            )}
          </button>
        </div>

        {/* Live Status Pill */}
        <div
          role="status"
          aria-live="polite"
          className={`inline-flex items-center gap-2.5 rounded-full px-5 py-2 text-base font-bold transition-colors ${isError
            ? "bg-terracotta/15 text-terracotta-dark"
            : isListening
              ? "bg-turmeric/45 text-charcoal"
              : isProcessing
                ? "bg-turmeric/30 text-charcoal"
                : isSpeaking
                  ? "bg-sage/25 text-forest"
                  : "bg-peach/65 text-charcoal"
            }`}
        >
          <span
            className={`h-2.5 w-2.5 rounded-full ${isError
              ? "bg-terracotta"
              : isListening
                ? "animate-pulse bg-terracotta-dark"
                : isProcessing
                  ? "animate-ping bg-terracotta"
                  : isSpeaking
                    ? "animate-pulse bg-forest"
                    : "bg-sage"
              }`}
          />
          <span>{statusLabel}</span>
        </div>

        <p className="mt-2 text-sm font-medium text-charcoal/70">
          {isListening ? t.micTapStop : t.micTapStart}
        </p>

        {/* Large Recognized-Text Display */}
        {displayedTranscript && (
          <div className="mt-5 w-full max-w-2xl rounded-2xl border-2 border-turmeric bg-ivory px-5 py-4 text-center shadow-sm">
            <div className="flex items-center justify-center gap-2">
              <p className="text-xs font-bold uppercase tracking-wider text-terracotta-dark">
                {interimText ? "Hearing now..." : "Recognized speech"}
              </p>
              {!interimText && speechConfidence !== null && (
                <span className="rounded-full bg-sage/20 px-2.5 py-0.5 text-[11px] font-bold text-forest">
                  {Math.round(speechConfidence * 100)}% voice match
                </span>
              )}
            </div>
            <p className="mt-1 text-xl font-bold text-charcoal sm:text-2xl">
              “{displayedTranscript}”
            </p>
          </div>
        )}

        {/* Speech Playback Controls */}
        <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
          <button
            type="button"
            onClick={onRepeat}
            className="inline-flex min-h-[46px] items-center gap-2 rounded-2xl border border-charcoal/15 bg-ivory px-5 py-2.5 text-base font-bold text-charcoal transition hover:bg-peach/60 active:scale-95"
          >
            <RotateCcw className="h-4 w-4 text-forest" />
            <span>{t.repeatBtn}</span>
          </button>

          {isSpeaking ? (
            <button
              type="button"
              onClick={onStopSpeaking}
              className="inline-flex min-h-[46px] items-center gap-2 rounded-2xl border border-terracotta/35 bg-terracotta/15 px-5 py-2.5 text-base font-bold text-terracotta-dark transition hover:bg-terracotta/25 active:scale-95"
            >
              <Square className="h-4 w-4 fill-current" />
              <span>{t.stopSpeakingBtn}</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={onRepeat}
              className="inline-flex min-h-[46px] items-center gap-2 rounded-2xl border border-sage/50 bg-sage/15 px-5 py-2.5 text-base font-bold text-forest transition hover:bg-sage/25 active:scale-95"
            >
              <Volume2 className="h-4 w-4" />
              <span>{language === "pa" ? "Sunao" : language === "hi" ? "Suno" : "Listen"}</span>
            </button>
          )}
        </div>
      </div>
    </section>
  );
}
