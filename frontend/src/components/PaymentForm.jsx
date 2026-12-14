import { useState } from "react";
import { createPayment } from "../api/paymentApi";

export default function PaymentForm({ onPaymentCreated }) {
  const [form, setForm] = useState({ sender: "", receiver: "", amount: 100, idempotency_key: crypto.randomUUID() });
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const handleChange = (event) => setForm({ ...form, [event.target.name]: event.target.value });

  async function handleSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setMessage("");
    try {
      const result = await createPayment({ ...form, amount: Number(form.amount) });
      setMessage(`Payment ${result.status.toLowerCase()}. Payment ID: ${result.id}`);
      setForm((old) => ({ ...old, amount: 100, idempotency_key: crypto.randomUUID() }));
      await onPaymentCreated?.();
    } catch (error) {
      setMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  return <form onSubmit={handleSubmit} className="card">
    <h2>Create Payment</h2>
    <input name="sender" value={form.sender} onChange={handleChange} placeholder="Sender name" required minLength="2" />
    <input name="receiver" value={form.receiver} onChange={handleChange} placeholder="Receiver name" required minLength="2" />
    <input name="amount" type="number" min="0.01" step="0.01" value={form.amount} onChange={handleChange} required />
    <button type="submit" disabled={busy}>{busy ? "Processing..." : "Pay"}</button>
    <p className="hint">Demo rule: payments over $5,000 are rejected. This is not a real payment gateway.</p>
    {message && <p className="hint">{message}</p>}
  </form>;
}
