const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function getToken() {
  return localStorage.getItem("payment_demo_token");
}

export function setToken(token) {
  if (token) localStorage.setItem("payment_demo_token", token);
  else localStorage.removeItem("payment_demo_token");
}

async function request(path, options = {}, authenticated = true) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const token = getToken();
  if (authenticated && token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}

export const registerUser = (payload) => request("/auth/register", { method: "POST", body: JSON.stringify(payload) }, false);
export const loginUser = (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }, false);
export const getCurrentUser = () => request("/auth/me");
export const getPayments = () => request("/payments/");
export const createPayment = (payload) => request("/payments/", { method: "POST", body: JSON.stringify(payload) });
export const getTransactions = () => request("/transactions/");

export const getFraudInsights = () => request("/assistant/fraud-insights");
export const askAssistant = (question) => request("/assistant/chat", { method: "POST", body: JSON.stringify({ question }) });

export const getFraudInsights = () => request("/assistant/fraud-insights");
export const askAssistant = (question) => request("/assistant/chat", { method: "POST", body: JSON.stringify({ question }) });
