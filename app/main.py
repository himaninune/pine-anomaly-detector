from fastapi import FastAPI
from app.models import Transaction, AnomalyResult
from app.detector import analyze_transaction
from app.agent import explain_anomaly_async
from pydantic import BaseModel

app = FastAPI(
    title="Pine Anomaly Detector",
    description="Detects and explains suspicious payment transactions",
    version="2.0.0"
)

class FullAnalysis(BaseModel):
    transaction_id: str
    is_anomaly: bool
    risk_score: float
    reasons: list[str]
    recommendation: str
    ai_explanation: str

@app.get("/health")
def health():
    return {"status": "ok", "service": "anomaly-detector", "version": "2.0.0"}

@app.post("/analyze", response_model=FullAnalysis)
async def analyze(transaction: Transaction):
    result = analyze_transaction(transaction)
    explanation = await explain_anomaly_async(transaction, result)
    return FullAnalysis(
        transaction_id=result.transaction_id,
        is_anomaly=result.is_anomaly,
        risk_score=result.risk_score,
        reasons=result.reasons,
        recommendation=result.recommendation,
        ai_explanation=explanation
    )