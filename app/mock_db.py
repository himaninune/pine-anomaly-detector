MERCHANT_RISK_DB = {
    "MERCH-001": {"risk_level": "high", "previous_flags": 5, "category": "electronics"},
    "MERCH-002": {"risk_level": "low", "previous_flags": 0, "category": "grocery"},
    "MERCH-003": {"risk_level": "medium", "previous_flags": 2, "category": "fuel"},
    "MERCH-999": {"risk_level": "high", "previous_flags": 12, "category": "unknown"},
}

CARD_VELOCITY_DB = {
    "4242": {"transactions_today": 8, "usual_daily_avg": 2, "last_location": "Mumbai"},
    "1234": {"transactions_today": 1, "usual_daily_avg": 3, "last_location": "Delhi"},
    "9999": {"transactions_today": 15, "usual_daily_avg": 1, "last_location": "unknown"},
}

LOCATION_RISK_DB = {
    "unknown":        {"risk": "critical", "reason": "Location could not be determined"},
    "foreign_proxy":  {"risk": "critical", "reason": "Transaction routed through proxy"},
    "mumbai":         {"risk": "low",      "reason": "Normal domestic location"},
    "delhi":          {"risk": "low",      "reason": "Normal domestic location"},
    "bangalore":      {"risk": "low",      "reason": "Normal domestic location"},
}