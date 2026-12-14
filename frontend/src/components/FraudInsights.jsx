import { useEffect, useState } from "react";
import { getFraudInsights } from "../api/assistantApi";

export default function FraudInsights() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);

  async function load() {
    setBusy(true);
    setError("");
    try { setData(await getFraudInsights()); }
    catch (err) { setError(err.message || "Unable to load fraud insights."); }
    finally { setBusy(false); }
  }

  useEffect(() => { load(); }, []);

  return <section className="card">
    <div className="row-between">
      <h2>Fraud & Spending Insights</h2>
      <button type="button" onClick={load} disabled={busy}>Refresh</button>
    </div>
    {busy && <p className="hint">Analyzing your transaction history...</p>}
    {error && <p className="error">{error}</p>}
    {data && <>
      <div className="insight-summary">
        <div><strong>{data.transaction_count}</strong><span>Transactions</span></div>
        <div><strong>{data.flagged_count}</strong><span>Flagged patterns</span></div>
        <div><strong>{data.risk_level.toUpperCase()}</strong><span>Heuristic risk level</span></div>
      </div>
      {data.findings.length === 0 ? <p className="success">No unusual patterns were detected by the current rules.</p> :
        data.findings.map((item, index) => <article className="finding" key={`${item.transaction_id}-${item.type}-${index}`}>
          <div className="row-between"><strong>{item.type.replaceAll("_", " ")}</strong><span className={`risk-${item.severity}`}>{item.severity}</span></div>
          <p>{item.reason}</p>
          <small>Transaction: {item.transaction_id} · Amount: {Number(item.amount).toFixed(2)}</small>
        </article>)}
      <p className="hint">{data.disclaimer}</p>
    </>}
  </section>;
}
