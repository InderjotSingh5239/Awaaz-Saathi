import React from "react";
import { History, ArrowLeft, ShieldCheck } from "lucide-react";
import { Link } from "react-router-dom";

export default function HistoryPage({ history }) {
  return (
    <main className="mx-auto max-w-4xl space-y-6 px-4 py-6 sm:px-6 sm:py-8">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-sage/25 text-forest">
            <History className="h-6 w-6" />
          </div>
          <div>
            <h1 className="font-display text-2xl font-bold text-charcoal">
              Recent Service History
            </h1>
            <p className="text-sm text-charcoal/70">
              Simulated session interactions (account numbers are masked for privacy).
            </p>
          </div>
        </div>
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 rounded-xl border border-charcoal/15 bg-white px-4 py-2 text-sm font-bold text-charcoal hover:bg-peach/50"
        >
          <ArrowLeft className="h-4 w-4" />
          <span>Back</span>
        </Link>
      </div>

      {history.length === 0 ? (
        <div className="rounded-3xl border border-charcoal/10 bg-white p-8 text-center shadow-card">
          <p className="text-lg font-semibold text-charcoal/80">
            No completed services in this session yet.
          </p>
          <p className="mt-1 text-sm text-charcoal/60">
            Try checking a demo electricity bill, exploring government schemes, or booking a simulated clinic appointment.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {history.map((item) => (
            <div
              key={item.id}
              className="flex flex-col justify-between gap-2 rounded-2xl border border-charcoal/10 bg-white p-4 shadow-card sm:flex-row sm:items-center"
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-peach px-2.5 py-0.5 text-xs font-bold uppercase text-terracotta-dark">
                    {item.service}
                  </span>
                  <span className="text-xs text-charcoal/60">{item.time}</span>
                </div>
                <p className="mt-1.5 text-base font-medium text-charcoal">{item.summary}</p>
              </div>
              <span className="inline-flex items-center gap-1 self-start rounded-full bg-sage/15 px-3 py-1 text-xs font-semibold text-forest sm:self-center">
                <ShieldCheck className="h-3.5 w-3.5" />
                Demo Record
              </span>
            </div>
          ))}
        </div>
      )}
    </main>
  );
}
