import React, { useState } from "react";
import { Calendar, Clock } from "lucide-react";

const TIME_SLOTS = ["09:30 AM", "10:00 AM", "11:30 AM", "02:30 PM", "04:00 PM", "05:30 PM"];

export default function ClinicQuickPicker({ activeService, activeStep, onSelectValue }) {
  const [selectedDate, setSelectedDate] = useState("");

  if (activeService !== "clinic_appointment") return null;

  if (activeStep === "ask_date") {
    const todayStr = new Date().toISOString().split("T")[0];
    return (
      <div className="rounded-3xl border border-sage/50 bg-sage/10 p-4 sm:p-5">
        <div className="flex items-center gap-2 text-sm font-bold text-forest">
          <Calendar className="h-4 w-4" />
          <span>Friendly Date Picker (or speak your date)</span>
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-3">
          <input
            type="date"
            min={todayStr}
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            aria-label="Choose appointment date"
            className="min-h-[46px] rounded-2xl border border-charcoal/20 bg-white px-4 py-2 text-base font-semibold text-charcoal focus:border-forest focus:outline-none focus:ring-2 focus:ring-turmeric"
          />
          <button
            type="button"
            disabled={!selectedDate}
            onClick={() => selectedDate && onSelectValue(selectedDate)}
            className="min-h-[46px] rounded-2xl bg-forest px-5 py-2 text-base font-bold text-white transition hover:bg-forest/90 disabled:cursor-not-allowed disabled:opacity-45 active:scale-95"
          >
            Use Selected Date
          </button>
        </div>
      </div>
    );
  }

  if (activeStep === "ask_time") {
    return (
      <div className="rounded-3xl border border-sage/50 bg-sage/10 p-4 sm:p-5">
        <div className="flex items-center gap-2 text-sm font-bold text-forest">
          <Clock className="h-4 w-4" />
          <span>Choose a Time Slot (or speak your preferred time)</span>
        </div>
        <div className="mt-3 flex flex-wrap gap-2.5">
          {TIME_SLOTS.map((slot) => (
            <button
              key={slot}
              type="button"
              onClick={() => onSelectValue(slot)}
              className="min-h-[44px] rounded-2xl border border-forest/25 bg-white px-4 py-2 text-sm font-bold text-charcoal shadow-sm transition hover:border-terracotta hover:bg-peach/50 active:scale-95 sm:text-base"
            >
              {slot}
            </button>
          ))}
        </div>
      </div>
    );
  }

  return null;
}
