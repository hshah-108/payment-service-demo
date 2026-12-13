from collections import defaultdict
from datetime import timedelta
from statistics import median


class FraudDetectionService:
    """Transparent heuristic checks. Flags require human review; they are not fraud verdicts."""
    def analyze(self, transactions):
        rows = sorted(transactions, key=lambda x: x.created_at)
        amounts = [float(x.amount) for x in rows if x.amount is not None and float(x.amount) > 0]
        typical = median(amounts) if amounts else 0.0
        findings, seen = [], set()

        def add(tx, kind, severity, reason):
            key = (tx.transaction_id, kind)
            if key not in seen:
                seen.add(key)
                findings.append({"transaction_id": tx.transaction_id, "amount": float(tx.amount),
                                 "status": tx.status, "created_at": tx.created_at.isoformat(),
                                 "detection_type": kind, "severity": severity, "reason": reason})

        # Compare to personal history only after enough observations exist.
        if len(amounts) >= 5 and typical > 0:
            for tx in rows:
                if float(tx.amount) >= typical * 3:
                    add(tx, "unusual_amount", "medium",
                        f"Amount is at least 3x the historical median ({typical:.2f}).")

        # Flag a burst once per transaction window; no assumption that it is malicious.
        for tx in rows:
            window = [x for x in rows if tx.created_at - timedelta(minutes=10) <= x.created_at <= tx.created_at]
            if len(window) >= 4:
                add(tx, "rapid_transactions", "high", f"{len(window)} transactions occurred within 10 minutes.")

        for tx in rows:
            window = [x for x in rows if tx.created_at - timedelta(minutes=30) <= x.created_at <= tx.created_at
                      and str(x.status).lower() in {"failed", "declined", "rejected"}]
            if len(window) >= 3:
                add(tx, "repeated_failures", "high", f"{len(window)} failed transactions occurred within 30 minutes.")

        high = sum(x["severity"] == "high" for x in findings)
        return {"total_transactions": len(rows), "flagged_count": len(findings),
                "typical_transaction_amount": round(typical, 2),
                "risk_level": "high" if high else "medium" if findings else "low",
                "findings": findings,
                "disclaimer": "Flags indicate patterns for review, not confirmed fraud."}
