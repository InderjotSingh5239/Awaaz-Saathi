import React from "react";
import {
  Zap,
  ExternalLink,
  CalendarCheck2,
  FileText,
  AlertCircle,
  CheckCircle2,
  Calendar,
  Clock,
  User,
  Gauge,
} from "lucide-react";

export function ElectricityBillCard({ bill }) {
  if (!bill) return null;
  const isPaid = bill.payment_status?.toLowerCase() === "paid";
  const unitsPct = Math.min(100, Math.round(((bill.consumption_units || 0) / 400) * 100));

  return (
    <div className="overflow-hidden rounded-3xl border-2 border-turmeric bg-white shadow-soft">
      {/* Top Provider Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-charcoal/10 bg-ivory px-5 py-4 sm:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-turmeric/45 text-charcoal shadow-sm">
            <Zap className="h-6 w-6" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-charcoal sm:text-xl">{bill.provider}</h3>
            <p className="text-xs font-bold uppercase tracking-wider text-terracotta-dark">
              Simulated Utility Statement
            </p>
          </div>
        </div>
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-4 py-1.5 text-sm font-bold ${isPaid ? "bg-sage/25 text-forest" : "bg-terracotta/15 text-terracotta-dark"
            }`}
        >
          <span className={`h-2 w-2 rounded-full ${isPaid ? "bg-forest" : "bg-terracotta"}`} />
          {bill.payment_status}
        </span>
      </div>

      {/* Highlighted Amount & Due Date Hero Banner */}
      <div className="grid grid-cols-1 gap-4 border-b border-charcoal/10 bg-turmeric/15 px-5 py-5 sm:grid-cols-2 sm:px-6">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-charcoal/65">
            Total Bill Amount
          </p>
          <p className="mt-1 font-display text-3xl font-bold text-terracotta-dark sm:text-4xl">
            Rs. {bill.bill_amount}
          </p>
        </div>
        <div className="flex flex-col justify-center sm:items-end">
          <p className="text-xs font-bold uppercase tracking-wider text-charcoal/65">
            Due Date (Last Date)
          </p>
          <div className="mt-1 inline-flex items-center gap-2 rounded-2xl bg-white px-4 py-2 text-lg font-bold text-charcoal shadow-sm">
            <Calendar className="h-5 w-5 text-terracotta" />
            <span>{bill.due_date}</span>
          </div>
        </div>
      </div>

      {/* Consumer & Billing Details Grid */}
      <div className="grid grid-cols-1 gap-4 p-5 sm:grid-cols-3 sm:p-6">
        <div className="rounded-2xl bg-ivory p-3.5">
          <p className="text-xs font-semibold text-charcoal/60">Consumer Name</p>
          <p className="mt-0.5 text-base font-bold text-charcoal">{bill.consumer_name}</p>
        </div>
        <div className="rounded-2xl bg-ivory p-3.5">
          <p className="text-xs font-semibold text-charcoal/60">Account Number</p>
          <p className="mt-0.5 font-mono text-base font-bold text-charcoal">{bill.account_number}</p>
        </div>
        <div className="rounded-2xl bg-ivory p-3.5">
          <p className="text-xs font-semibold text-charcoal/60">Billing Month</p>
          <p className="mt-0.5 text-base font-bold text-charcoal">{bill.billing_month}</p>
        </div>

        {/* Consumption Units Visual Meter */}
        <div className="rounded-2xl bg-ivory p-3.5 sm:col-span-3">
          <div className="flex items-center justify-between text-sm">
            <span className="inline-flex items-center gap-1.5 font-semibold text-charcoal/75">
              <Gauge className="h-4 w-4 text-forest" />
              Electricity Consumption
            </span>
            <span className="font-bold text-charcoal">{bill.consumption_units} Units (kWh)</span>
          </div>
          <div className="mt-2 h-2.5 w-full overflow-hidden rounded-full bg-charcoal/10">
            <div
              className="h-full rounded-full bg-forest transition-all duration-500"
              style={{ width: `${unitsPct}%` }}
            />
          </div>
        </div>
      </div>

      <div className="border-t border-charcoal/10 bg-ivory/70 px-5 py-3 text-xs text-charcoal/70 sm:px-6">
        Demo Notice: This bill is from simulated JSON data for demonstration purposes only. No real electricity board connection or payment is active.
      </div>
    </div>
  );
}

export function SchemeResultsCard({ schemes }) {
  if (!schemes) return null;

  return (
    <div className="space-y-4">
      <div className="flex items-start gap-3 rounded-2xl border border-turmeric bg-turmeric/25 p-4 text-sm font-medium text-charcoal shadow-sm">
        <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-terracotta-dark" />
        <span>
          <strong>Prototype Guidance:</strong> These results are simulated guidance based on your answers and are not official eligibility confirmation.
        </span>
      </div>

      {schemes.length === 0 ? (
        <div className="rounded-3xl border border-charcoal/10 bg-white p-6 text-center text-base text-charcoal/75 shadow-card">
          No matching demo schemes found for these criteria. Try selecting "All Suitable" or ask again.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {schemes.map((s) => (
            <div
              key={s.id}
              className="rounded-3xl border border-charcoal/10 bg-white p-5 shadow-card transition hover:border-sage sm:p-6"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="mb-1.5 flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-center gap-1 rounded-full bg-sage/20 px-3 py-0.5 text-xs font-bold text-forest">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Profile Match
                    </span>
                    <span className="rounded-full bg-peach px-3 py-0.5 text-xs font-bold uppercase text-terracotta-dark">
                      {s.category}
                    </span>
                  </div>
                  <h3 className="font-display text-lg font-bold text-charcoal sm:text-xl">
                    {s.name}
                  </h3>
                </div>
              </div>

              <p className="mt-2 text-base leading-relaxed text-charcoal/80">{s.purpose}</p>

              {/* Benefits Highlight Box */}
              <div className="mt-4 rounded-2xl border border-turmeric/50 bg-turmeric/15 p-3.5">
                <p className="text-xs font-bold uppercase tracking-wider text-terracotta-dark">
                  Possible Benefits
                </p>
                <p className="mt-0.5 text-base font-bold text-charcoal">{s.possible_benefits}</p>
              </div>

              <div className="mt-3 grid grid-cols-1 gap-3 rounded-2xl bg-ivory p-4 text-sm sm:grid-cols-2">
                <div>
                  <span className="font-bold text-charcoal">Target Beneficiaries: </span>
                  <span className="text-charcoal/80">{s.target_beneficiaries}</span>
                </div>
                <div>
                  <span className="font-bold text-charcoal">Basic Eligibility: </span>
                  <span className="text-charcoal/80">{s.basic_eligibility_text}</span>
                </div>
              </div>

              <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-charcoal/10 pt-3.5">
                <div className="flex flex-wrap items-center gap-1.5 text-xs">
                  <FileText className="h-4 w-4 text-forest" />
                  <span className="font-bold text-charcoal">Documents:</span>
                  {s.documents_required.map((doc) => (
                    <span
                      key={doc}
                      className="rounded-xl border border-sage/30 bg-sage/10 px-2.5 py-1 font-semibold text-forest"
                    >
                      {doc}
                    </span>
                  ))}
                </div>

                {s.official_link && (
                  <a
                    href={s.official_link}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex min-h-[38px] items-center gap-1.5 rounded-xl bg-peach/60 px-3.5 py-1.5 text-sm font-bold text-terracotta-dark transition hover:bg-peach"
                  >
                    <span>Official Portal</span>
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export function ClinicAppointmentCard({ appointment }) {
  if (!appointment) return null;

  return (
    <div className="overflow-hidden rounded-3xl border-2 border-sage bg-white shadow-soft">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-charcoal/10 bg-sage/15 px-5 py-4 sm:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-forest text-white shadow-sm">
            <CalendarCheck2 className="h-6 w-6" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-charcoal sm:text-xl">{appointment.clinic_name}</h3>
            <p className="text-xs font-bold uppercase tracking-wider text-forest">
              {appointment.status}
            </p>
          </div>
        </div>
        <span className="rounded-full border border-turmeric bg-turmeric/40 px-4 py-1.5 font-mono text-sm font-bold text-charcoal">
          Ref: {appointment.reference_number}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4 p-5 sm:grid-cols-3 sm:p-6">
        <div className="flex items-center gap-3 rounded-2xl bg-ivory p-3.5">
          <User className="h-5 w-5 text-terracotta" />
          <div>
            <p className="text-xs font-semibold text-charcoal/60">Patient Name</p>
            <p className="text-base font-bold text-charcoal">{appointment.patient_name}</p>
          </div>
        </div>
        <div className="flex items-center gap-3 rounded-2xl bg-ivory p-3.5">
          <Calendar className="h-5 w-5 text-forest" />
          <div>
            <p className="text-xs font-semibold text-charcoal/60">Preferred Date</p>
            <p className="text-base font-bold text-charcoal">{appointment.date}</p>
          </div>
        </div>
        <div className="flex items-center gap-3 rounded-2xl bg-ivory p-3.5">
          <Clock className="h-5 w-5 text-terracotta" />
          <div>
            <p className="text-xs font-semibold text-charcoal/60">Preferred Time</p>
            <p className="text-base font-bold text-charcoal">{appointment.time}</p>
          </div>
        </div>
      </div>

      <div className="border-t border-charcoal/10 bg-peach/45 px-5 py-3 text-xs font-semibold text-charcoal sm:px-6">
        Simulated Booking Notice: This is a demo appointment reference and has NOT been sent to a real clinic.
      </div>
    </div>
  );
}
