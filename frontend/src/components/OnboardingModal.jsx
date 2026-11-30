import React from "react";
import { Mic, MessageSquare, Volume2, X, Sparkles } from "lucide-react";

export default function OnboardingModal({ isOpen, onClose }) {
  if (!isOpen) return null;

  const steps = [
    {
      icon: Mic,
      title: "1. Tap the microphone",
      desc: "Press the big terracotta microphone button once to start speaking.",
    },
    {
      icon: MessageSquare,
      title: "2. Speak naturally",
      desc: "Speak in Punjabi, Hindi, English, or a mix—for example, 'Mera bijli da bill check karo.'",
    },
    {
      icon: Volume2,
      title: "3. Listen to the answer",
      desc: "Awaaz Saathi replies with clear voice and large readable text. You can also tap any card or type.",
    },
  ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-charcoal/45 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="onboarding-title"
    >
      <div className="w-full max-w-lg overflow-hidden rounded-3xl border border-charcoal/10 bg-ivory shadow-2xl">
        <div className="warm-cultural-border h-1.5 w-full" aria-hidden="true" />
        <div className="p-6 sm:p-7">
          <div className="flex items-start justify-between gap-3">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-turmeric/35 px-3 py-1 text-xs font-bold text-charcoal">
                <Sparkles className="h-3.5 w-3.5 text-terracotta-dark" />
                Voice-First Guide
              </span>
              <h2 id="onboarding-title" className="mt-2 font-display text-2xl font-bold text-charcoal">
                Welcome to Awaaz Saathi
              </h2>
              <p className="mt-1 text-sm text-charcoal/75">
                Your friendly companion for everyday digital services.
              </p>
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close guide"
              className="flex h-10 w-10 items-center justify-center rounded-xl text-charcoal/60 transition hover:bg-peach/60 hover:text-charcoal"
            >
              <X className="h-5 w-5" />
            </button>
          </div>

          <div className="mt-5 space-y-3">
            {steps.map((s) => {
              const Icon = s.icon;
              return (
                <div
                  key={s.title}
                  className="flex items-start gap-3.5 rounded-2xl border border-charcoal/10 bg-white p-4 shadow-card"
                >
                  <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-peach text-terracotta">
                    <Icon className="h-5 w-5" />
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-charcoal">{s.title}</h3>
                    <p className="mt-0.5 text-sm leading-relaxed text-charcoal/75">{s.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>

          <button
            type="button"
            onClick={onClose}
            className="mt-6 min-h-[50px] w-full rounded-2xl bg-terracotta py-3.5 text-base font-bold text-white shadow-md transition hover:bg-terracotta-dark active:scale-[0.99]"
          >
            Chalo Shuru Kariye (Get Started)
          </button>
        </div>
      </div>
    </div>
  );
}
