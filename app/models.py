from pydantic import BaseModel
from datetime import datetime

class Transaction(BaseModel):
    transaction_id: str
    merchant_id: str
    amount: float
    currency: str = "INR"
    timestamp: datetime
    location: str
    card_last4: str

class AnomalyResult(BaseModel):
    transaction_id: str
    is_anomaly: bool
    risk_score: float      # 0.0 to 1.0
    reasons: list[str]
    recommendation: str