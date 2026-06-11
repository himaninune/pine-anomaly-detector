from app.models import Transaction, AnomalyResult

LARGE_AMOUNT_THRESHOLD = 50000   # INR
SUSPICIOUS_LOCATIONS = ["unknown", "foreign_proxy"]

def analyze_transaction(txn: Transaction) -> AnomalyResult:
    reasons = []
    risk = 0.0

    # Rule 1: unusually large amount
    if txn.amount > LARGE_AMOUNT_THRESHOLD:
        reasons.append(f"Large amount: ₹{txn.amount:,.0f} exceeds threshold")
        risk += 0.4

    # Rule 2: suspicious location
    if txn.location.lower() in SUSPICIOUS_LOCATIONS:
        reasons.append(f"Suspicious location: {txn.location}")
        risk += 0.4

    # Rule 3: round number amounts (often fraud signals)
    if txn.amount % 1000 == 0 and txn.amount >= 10000:
        reasons.append("Round-number large amount — common fraud pattern")
        risk += 0.2

    risk = min(risk, 1.0)
    is_anomaly = risk >= 0.5

    recommendation = (
        "BLOCK transaction and alert customer" if risk >= 0.8
        else "FLAG for manual review" if risk >= 0.5
        else "APPROVE — no anomaly detected"
    )

    return AnomalyResult(
        transaction_id=txn.transaction_id,
        is_anomaly=is_anomaly,
        risk_score=round(risk, 2),
        reasons=reasons,
        recommendation=recommendation
    )