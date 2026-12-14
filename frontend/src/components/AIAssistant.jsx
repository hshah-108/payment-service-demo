import { useState } from "react";
import { askAssistant } from "../api/assistantApi";

export default function AIAssistant() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    const q = question.trim();
    if (!q || busy) return;
    setMessages((items) => [...items, { role: "user", text: q }]);
    setQuestion("");
    setBusy(true);
    setError("");
    try {
      const result = await askAssistant(q);
      setMessages((items) => [...items, { role: "assistant", text: result.answer }]);
    } catch (err) {
      setError(err.message || "Unable to contact the AI assistant.");
    } finally {
      setBusy(false);
    }
  }

  return <section className="card">
    <h2>AI Transaction Assistant</h2>
    <p className="hint">Ask about your own payment history, spending patterns, or payment policies.</p>
    <div className="ai-messages" aria-live="polite">
      {messages.map((message, index) => <div className={`ai-message ${message.role}`} key={index}>
        <strong>{message.role === "user" ? "You" : "Assistant"}</strong>
        <p>{message.text}</p>
      </div>)}
      {busy && <p className="hint">Gemini is preparing an answer...</p>}
    </div>
    <form className="ai-form" onSubmit={submit}>
      <input value={question} onChange={(e) => setQuestion(e.target.value)}
        placeholder="e.g. Summarize my recent transactions" maxLength={1500} />
      <button disabled={busy || !question.trim()}>{busy ? "Thinking..." : "Ask"}</button>
    </form>
    {error && <p className="error">{error}</p>}
    <p className="hint">AI answers are informational. An anomaly is not proof of fraud.</p>
  </section>;
}
