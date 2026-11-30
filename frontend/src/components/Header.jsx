import React from "react";
import { HelpCircle, History, Home, ShieldCheck, Globe } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import { LANGUAGES, UI_TEXT } from "../utils/i18n";

export default function Header({ language, onChangeLanguage, onOpenHelp, onOpenPrivacy }) {
  const t = UI_TEXT[language] || UI_TEXT.pa;
  const location = useLocation();

  return (
    <header className="sticky top-0 z-30 border-b border-charcoal/10 bg-ivory/95 backdrop-blur-md">
      {/* Subtle 3px warm cultural accent bar */}
      <div className="warm-cultural-border h-1 w-full opacity-85" aria-hidden="true" />

      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
        {/* Brand Logo & Wordmark */}
        <Link
          to="/"
          className="group flex items-center gap-3 rounded-2xl p-1 transition focus:outline-none focus-visible:ring-4 focus-visible:ring-turmeric/60"
        >
          <div className="relative flex h-12 w-12 items-center justify-center rounded-2xl bg-terracotta text-white shadow-card transition-transform group-hover:scale-105 group-active:scale-95">
            {/* Minimalist Diya-Acoustic Emblem */}
            <svg viewBox="0 0 40 40" className="h-8 w-8" fill="none" aria-hidden="true">
              <circle cx="20" cy="20" r="17" stroke="#F3C969" strokeWidth="1.8" strokeOpacity="0.65" />
              <path
                d="M20 9.5v21M14 14.5v11M26 14.5v11M8.5 17.5v5M31.5 17.5v5"
                stroke="currentColor"
                strokeWidth="2.6"
                strokeLinecap="round"
              />
              <circle cx="20" cy="6.5" r="1.8" fill="#F3C969" />
            </svg>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-display text-xl font-bold tracking-tight text-charcoal sm:text-2xl">
                Awaaz Saathi
              </span>
              <span className="hidden rounded-full border border-turmeric bg-turmeric/35 px-2.5 py-0.5 text-[11px] font-bold tracking-wide text-charcoal sm:inline-block">
                PROTOTYPE
              </span>
            </div>
            <p className="text-xs font-medium text-charcoal/70 sm:text-sm">{t.tagline}</p>
          </div>
        </Link>

        {/* Accessible Controls */}
        <div className="flex flex-wrap items-center gap-2">
          {/* Navigation */}
          {location.pathname === "/history" ? (
            <Link
              to="/"
              className="inline-flex min-h-[42px] items-center gap-1.5 rounded-2xl border border-charcoal/15 bg-white px-3.5 py-2 text-sm font-bold text-charcoal shadow-sm transition hover:bg-peach/50 active:scale-95"
            >
              <Home className="h-4 w-4 text-terracotta" />
              <span>{t.homeNav}</span>
            </Link>
          ) : (
            <Link
              to="/history"
              className="inline-flex min-h-[42px] items-center gap-1.5 rounded-2xl border border-charcoal/15 bg-white px-3.5 py-2 text-sm font-bold text-charcoal shadow-sm transition hover:bg-peach/50 active:scale-95"
            >
              <History className="h-4 w-4 text-forest" />
              <span className="hidden sm:inline">{t.historyNav}</span>
            </Link>
          )}

          {/* Language Selector */}
          <div
            className="inline-flex min-h-[42px] items-center gap-1 rounded-2xl border border-charcoal/15 bg-white p-1 shadow-sm"
            role="group"
            aria-label="Language Selector"
          >
            <Globe className="ml-1.5 h-4 w-4 text-forest" aria-hidden="true" />
            {LANGUAGES.map((lang) => {
              const active = language === lang.code;
              return (
                <button
                  key={lang.code}
                  type="button"
                  onClick={() => onChangeLanguage(lang.code)}
                  className={`min-h-[34px] rounded-xl px-3 py-1 text-sm font-bold transition active:scale-95 ${active
                      ? "bg-forest text-white shadow-sm"
                      : "text-charcoal/80 hover:bg-peach/60"
                    }`}
                  aria-pressed={active}
                >
                  <span className="sm:hidden">{lang.code.toUpperCase()}</span>
                  <span className="hidden sm:inline">{lang.label}</span>
                </button>
              );
            })}
          </div>

          {/* Privacy Indicator */}
          <button
            type="button"
            onClick={onOpenPrivacy}
            className="inline-flex min-h-[42px] items-center gap-1.5 rounded-2xl border border-sage/60 bg-sage/15 px-3.5 py-2 text-xs font-bold text-forest transition hover:bg-sage/25 active:scale-95 sm:text-sm"
            title="Privacy & Demo Mode Info"
          >
            <ShieldCheck className="h-4 w-4 shrink-0" />
            <span className="hidden md:inline">{t.privacyBadge}</span>
          </button>

          {/* Help Button */}
          <button
            type="button"
            onClick={onOpenHelp}
            className="inline-flex min-h-[42px] items-center gap-1.5 rounded-2xl border border-charcoal/15 bg-white px-3.5 py-2 text-sm font-bold text-charcoal shadow-sm transition hover:bg-turmeric/30 active:scale-95"
          >
            <HelpCircle className="h-4 w-4 text-terracotta" />
            <span>{t.helpBtn}</span>
          </button>
        </div>
      </div>
    </header>
  );
}
