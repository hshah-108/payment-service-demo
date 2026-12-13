import { useEffect, useState } from "react";
import { getFraudInsights } from "../api/paymentApi";

export default function FraudInsights() {
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);
  async function refresh() {
    setBusy(true); setError("");
    try { setReport(await getFraudInsights()); }
    catch (e) { setError(e.message || "Could not load fraud insights."); }
    finally { setBusy(false); }
  }
  useEffect(() => { refresh(); }, []);
  return <section className="card">
    <div className="row-between"><h2>Fraud & Spending Insights</h2><button onClick={refresh} disabled={busy}>Refresh</button></div>
    {busy && <p>Analyzing your transaction history…</p>}
    {error && <p className="error">{error}</p>}
    {report && <>
      <div className="insight-stats">
        <div><strong>{report.total_transactions}</strong><span>Transactions</span></div>
        <div><strong>{report.flagged_count}</strong><span>Flagged for review</span></div>
        <div><strong>{report.risk_level.toUpperCase()}</strong><span>Rule-based signal</span></div>
      </div>
      <p className="hint">Typical transaction amount: ${Number(report.typical_transaction_amount || 0).toFixed(2)}</p>
      {report.findings.length === 0 ? <p>No unusual activity was detected by the current rules.</p> : report.findings.map((f, i) =>
        <article className="finding" key={`${f.transaction_id}-${f.detection_type}-${i}`}>
          <div className="row-between"><strong>{f.detection_type.replaceAll("_", " ")}</strong><span className={`risk ${f.severity}`}>{f.severity}</span></div>
          <p>{f.reason}</p><small>Transaction {f.transaction_id} · ${Number(f.amount).toFixed(2)} · {f.status}</small>
        </article>)}
      <p className="hint">{report.disclaimer}</p>
    </>}
  </section>;
}
