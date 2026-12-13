import { useState } from "react";
import { askAssistant } from "../api/paymentApi";

const suggestions = ["Summarize my recent transactions", "Are there any unusual spending patterns?", "Explain the suspicious activity flags", "What should I do if I don't recognize a payment?"];
export default function AIAssistant() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  async function send(value = question) {
    const q = value.trim(); if (!q || busy) return;
    setQuestion(""); setMessages(old => [...old, { role: "user", text: q }]); setBusy(true);
    try {
      const result = await askAssistant(q);
      setMessages(old => [...old, { role: "assistant", text: result.answer, sources: result.sources || [] }]);
    } catch (e) {
      setMessages(old => [...old, { role: "assistant", text: e.message || "The assistant could not respond." }]);
    } finally { setBusy(false); }
  }
  return <section className="card">
    <h2>AI Transaction Assistant</h2>
    <p className="hint">Ask questions about your own transaction history and payment guidance.</p>
    <div className="suggestions">{suggestions.map(s => <button type="button" key={s} onClick={() => send(s)} disabled={busy}>{s}</button>)}</div>
    <div className="chat-log" aria-live="polite">
      {messages.map((m, i) => <div className={`chat-message ${m.role}`} key={i}><strong>{m.role === "user" ? "You" : "Assistant"}</strong><p>{m.text}</p>{m.sources?.length > 0 && <small>Knowledge sources: {m.sources.join(", ")}</small>}</div>)}
      {busy && <p className="hint">Thinking…</p>}
    </div>
    <form className="chat-form" onSubmit={e => { e.preventDefault(); send(); }}>
      <input value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask about your transactions…" maxLength={2000} />
      <button disabled={busy || !question.trim()}>Send</button>
    </form>
  </section>;
}
