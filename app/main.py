from fastapi import FastAPI
from app.models import Transaction, AnomalyResult
from app.detector import analyze_transaction

app = FastAPI(
    title="Pine Anomaly Detector",
    description="Detects suspicious payment transactions",
    version="1.0.0"
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "anomaly-detector"}

@app.post("/analyze", response_model=AnomalyResult)
def analyze(transaction: Transaction):
    return analyze_transaction(transaction)