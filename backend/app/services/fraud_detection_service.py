from collections import defaultdict
from datetime import timedelta
from statistics import median

class FraudDetectionService:
    """Transparent heuristic flags for human review; not a fraud verdict."""
    def analyze(self, transactions):
        ordered = sorted(transactions, key=lambda x: x.created_at)
        amounts = [float(t.amount) for t in ordered if t.amount is not None and float(t.amount) > 0]
        baseline = median(amounts) if amounts else 0.0
        findings = []
        seen = set()

        if len(amounts) >= 5 and baseline > 0:
            for t in ordered:
                amount = float(t.amount or 0)
                if amount >= baseline * 3:
                    key = (t.transaction_id, "amount_outlier")
                    if key not in seen:
                        findings.append({
                            "transaction_id": t.transaction_id,
                            "amount": amount,
                            "severity": "medium",
                            "type": "amount_outlier",
                            "reason": f"Amount is at least 3 times the historical median ({baseline:.2f})."
                        })
                        seen.add(key)

        for t in ordered:
            start = t.created_at - timedelta(minutes=10)
            recent = [x for x in ordered if start <= x.created_at <= t.created_at]
            if len(recent) >= 4:
                key = (t.transaction_id, "rapid_activity")
                if key not in seen:
                    findings.append({
                        "transaction_id": t.transaction_id,
                        "amount": float(t.amount or 0),
                        "severity": "high",
                        "type": "rapid_activity",
                        "reason": f"{len(recent)} transactions occurred within 10 minutes."
                    })
                    seen.add(key)
                break

        for t in ordered:
            start = t.created_at - timedelta(minutes=30)
            failed = [x for x in ordered if start <= x.created_at <= t.created_at
                      and str(x.status).lower() in {"failed", "declined", "rejected"}]
            if len(failed) >= 3:
                key = (t.transaction_id, "repeated_failures")
                if key not in seen:
                    findings.append({
                        "transaction_id": t.transaction_id,
                        "amount": float(t.amount or 0),
                        "severity": "high",
                        "type": "repeated_failures",
                        "reason": f"{len(failed)} failed/declined transactions occurred within 30 minutes."
                    })
                    seen.add(key)
                break

        return {
            "transaction_count": len(ordered),
            "baseline_median_amount": round(baseline, 2),
            "flagged_count": len(findings),
            "risk_level": "high" if any(x["severity"] == "high" for x in findings)
                          else "medium" if findings else "low",
            "findings": findings,
            "disclaimer": "Flags indicate unusual patterns for review, not confirmed fraud."
        }
