import { getToken } from "./paymentApi";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function assistantRequest(path, options = {}) {
  const token = getToken();
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}

export const getFraudInsights = () => assistantRequest("/assistant/fraud-insights");
export const askAssistant = (question) =>
  assistantRequest("/assistant/chat", {
    method: "POST",
    body: JSON.stringify({ question }),
  });
