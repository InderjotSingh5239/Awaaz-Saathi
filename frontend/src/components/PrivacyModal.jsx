import React from "react";
import { ShieldCheck, X } from "lucide-react";

export default function PrivacyModal({ isOpen, onClose }) {
  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-charcoal/45 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="privacy-title"
    >
      <div className="w-full max-w-lg overflow-hidden rounded-3xl border border-charcoal/10 bg-ivory shadow-2xl">
        <div className="warm-cultural-border h-1.5 w-full" aria-hidden="true" />
        <div className="p-6 sm:p-7">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-sage/25 text-forest">
                <ShieldCheck className="h-6 w-6" />
              </div>
              <h2 id="privacy-title" className="font-display text-xl font-bold text-charcoal sm:text-2xl">
                Privacy & Demo Transparency
              </h2>
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close privacy info"
              className="flex h-10 w-10 items-center justify-center rounded-xl text-charcoal/60 transition hover:bg-peach/60 hover:text-charcoal"
            >
              <X className="h-5 w-5" />
            </button>
          </div>

          <ul className="mt-5 space-y-3 rounded-2xl border border-charcoal/10 bg-white p-5 text-sm leading-relaxed text-charcoal/85 shadow-card sm:text-base">
            <li>
              • <strong>No sensitive credentials:</strong> Awaaz Saathi never asks for passwords, OTPs, bank PINs, or payment details.
            </li>
            <li>
              • <strong>Browser speech processing:</strong> Voice recognition and speech playback use your browser's built-in Web Speech APIs.
            </li>
            <li>
              • <strong>Local simulated data:</strong> All electricity bills, government schemes, and clinic bookings are demonstration data stored locally in this prototype.
            </li>
            <li>
              • <strong>Privacy-first history:</strong> Account numbers are masked in local service history and are never exposed in logs.
            </li>
          </ul>

          <button
            type="button"
            onClick={onClose}
            className="mt-5 min-h-[48px] w-full rounded-2xl bg-forest py-3 text-base font-bold text-white transition hover:bg-forest/90 active:scale-[0.99]"
          >
            Samajh Gaya (Got it)
          </button>
        </div>
      </div>
    </div>
  );
}
