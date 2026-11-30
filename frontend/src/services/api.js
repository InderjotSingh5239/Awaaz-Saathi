/**
 * REST API client for Awaaz Saathi backend.
 * Uses relative /api path (proxied in Vite & Nginx) or VITE_API_BASE_URL if set.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

export async function checkBackendHealth() {
  try {
    const res = await fetch(`${API_BASE}/api/health`);
    if (!res.ok) return { ok: false };
    return await res.json();
  } catch {
    return { ok: false };
  }
}

export async function sendConversationMessage({ sessionId, text, language, action = null }) {
  const res = await fetch(`${API_BASE}/api/conversation/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: sessionId,
      text,
      language,
      action,
    }),
  });

  if (!res.ok) {
    const errText = await res.text().catch(() => "Backend error");
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return await res.json();
}
