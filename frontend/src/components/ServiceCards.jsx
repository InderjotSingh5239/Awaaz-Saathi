import React from "react";
import { Zap, Landmark, CalendarHeart, ArrowRight } from "lucide-react";
import { UI_TEXT } from "../utils/i18n";

const CARD_THEMES = {
  electricity: {
    icon: Zap,
    bg: "bg-peach/55 hover:bg-peach",
    iconWrap: "bg-turmeric/35 text-charcoal",
    example: "“Mera bijli da bill check karo”",
  },
  schemes: {
    icon: Landmark,
    bg: "bg-sage/15 hover:bg-sage/25",
    iconWrap: "bg-forest text-white",
    example: "“Mere layi kehri scheme hai?”",
  },
  clinic: {
    icon: CalendarHeart,
    bg: "bg-white hover:bg-peach/40",
    iconWrap: "bg-terracotta text-white",
    example: "“Clinic appointment chahidi hai”",
  },
};

export default function ServiceCards({ language, onSelectService }) {
  const t = UI_TEXT[language] || UI_TEXT.pa;

  return (
    <section aria-label={t.servicesTitle}>
      <div className="mb-3.5 flex items-center justify-between">
        <h2 className="font-display text-xl font-bold text-charcoal sm:text-2xl">
          {t.servicesTitle}
        </h2>
        <span className="text-xs font-semibold text-charcoal/60 sm:text-sm">
          Tap any card to start
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {t.services.map((svc) => {
          const theme = CARD_THEMES[svc.id] || CARD_THEMES.electricity;
          const Icon = theme.icon;
          return (
            <button
              key={svc.id}
              type="button"
              onClick={() => onSelectService(svc.prompt)}
              className={`group flex min-h-[190px] flex-col justify-between rounded-3xl border border-charcoal/10 p-6 text-left shadow-card transition-all duration-200 hover:-translate-y-1 hover:border-terracotta/45 hover:shadow-soft focus:outline-none focus-visible:ring-4 focus-visible:ring-turmeric/60 active:scale-[0.98] ${theme.bg}`}
            >
              <div>
                <div
                  className={`mb-4 inline-flex h-14 w-14 items-center justify-center rounded-2xl shadow-sm transition-transform group-hover:scale-105 ${theme.iconWrap}`}
                >
                  <Icon className="h-7 w-7" />
                </div>
                <h3 className="text-xl font-bold text-charcoal">{svc.title}</h3>
                <p className="mt-1 text-base leading-snug text-charcoal/75">{svc.desc}</p>
                <p className="mt-2.5 text-xs font-semibold italic text-charcoal/60">
                  {theme.example}
                </p>
              </div>

              <div className="mt-5 inline-flex items-center gap-1.5 text-sm font-bold text-forest group-hover:text-terracotta-dark">
                <span>
                  {language === "pa" ? "Shuru karo" : language === "hi" ? "Shuru karein" : "Start now"}
                </span>
                <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1.5" />
              </div>
            </button>
          );
        })}
      </div>
    </section>
  );
}
