import React, { useEffect, useRef } from "react";
import { Bot, User, Cpu } from "lucide-react";

export default function ConversationTimeline({ messages, statusKey, onQuickAction }) {
  const endRef = useRef(null);
  const isThinking = statusKey === "understanding" || statusKey === "preparing";

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages, isThinking]);

  return (
    <section
      aria-label="Conversation Timeline"
      className="rounded-3xl border border-charcoal/10 bg-white p-4 shadow-soft sm:p-6"
    >
      <div className="mb-4 flex items-center justify-between border-b border-charcoal/10 pb-3">
        <div className="flex items-center gap-2.5">
          <div className="h-2.5 w-2.5 rounded-full bg-sage" />
          <h2 className="font-display text-lg font-bold text-charcoal sm:text-xl">
            Conversation
          </h2>
        </div>
        <span className="rounded-full bg-ivory px-3 py-1 text-xs font-semibold text-charcoal/70">
          Voice + Text
        </span>
      </div>

      <div className="max-h-[440px] space-y-4 overflow-y-auto pr-1">
        {messages.map((msg) => {
          const isUser = msg.sender === "user";
          return (
            <div key={msg.id} className={`flex flex-col ${isUser ? "items-end" : "items-start"}`}>
              <div
                className={`flex max-w-[94%] items-start gap-3 rounded-3xl px-4 py-3.5 shadow-sm sm:max-w-[82%] sm:px-5 sm:py-4 ${isUser
                    ? "rounded-br-md bg-forest text-white"
                    : "rounded-bl-md border border-charcoal/10 bg-ivory text-charcoal"
                  }`}
              >
                <div
                  className={`mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-2xl ${isUser ? "bg-white/15 text-white" : "bg-peach text-terracotta"
                    }`}
                >
                  {isUser ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-base font-medium leading-relaxed sm:text-lg">{msg.text}</p>
                  <div className="mt-2 flex flex-wrap items-center gap-2 text-xs opacity-75">
                    <span>{msg.timestamp}</span>
                    {!isUser && msg.intent && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-charcoal/5 px-2.5 py-0.5 font-semibold">
                        <Cpu className="h-3 w-3 text-forest" />
                        {msg.intent} ({Math.round((msg.confidence || 0) * 100)}%)
                      </span>
                    )}
                  </div>
                </div>
              </div>

              {/* Quick Action Buttons */}
              {!isUser && msg.quickActions && msg.quickActions.length > 0 && (
                <div className="mt-2.5 flex flex-wrap gap-2 pl-2">
                  {msg.quickActions.map((btn, idx) => {
                    const variantClass =
                      btn.variant === "primary"
                        ? "bg-terracotta text-white shadow-sm hover:bg-terracotta-dark"
                        : btn.variant === "danger"
                          ? "border border-terracotta/40 bg-terracotta/10 text-terracotta-dark hover:bg-terracotta/20"
                          : btn.variant === "ghost"
                            ? "border border-charcoal/15 bg-white text-charcoal hover:bg-peach/40"
                            : "border border-forest/25 bg-sage/15 text-forest hover:bg-sage/25";
                    return (
                      <button
                        key={`${msg.id}-btn-${idx}`}
                        type="button"
                        onClick={() => onQuickAction(btn)}
                        className={`min-h-[44px] rounded-2xl px-4 py-2 text-sm font-bold transition active:scale-95 focus:outline-none focus-visible:ring-2 focus-visible:ring-turmeric sm:text-base ${variantClass}`}
                      >
                        {btn.label}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}

        {/* Thinking / Processing Indicator */}
        {isThinking && (
          <div className="flex items-start">
            <div className="flex items-center gap-3 rounded-3xl rounded-bl-md border border-charcoal/10 bg-ivory px-5 py-3.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-2xl bg-turmeric/40 text-terracotta-dark">
                <Bot className="h-4 w-4" />
              </div>
              <div className="flex items-center gap-1.5" aria-label="Thinking">
                <span className="thinking-dot h-2.5 w-2.5 rounded-full bg-terracotta" />
                <span className="thinking-dot h-2.5 w-2.5 rounded-full bg-turmeric" style={{ animationDelay: "0.2s" }} />
                <span className="thinking-dot h-2.5 w-2.5 rounded-full bg-sage" style={{ animationDelay: "0.4s" }} />
              </div>
            </div>
          </div>
        )}

        <div ref={endRef} />
      </div>
    </section>
  );
}
