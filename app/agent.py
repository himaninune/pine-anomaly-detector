import os
import asyncio
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

from app.models import Transaction, AnomalyResult
from app.mock_db import MERCHANT_RISK_DB, CARD_VELOCITY_DB, LOCATION_RISK_DB

load_dotenv()


def check_merchant_risk(merchant_id: str) -> dict:
    """Check the fraud risk level of a merchant by their ID."""
    data = MERCHANT_RISK_DB.get(merchant_id, {
        "risk_level": "unknown",
        "previous_flags": 0,
        "category": "unknown"
    })
    return {"merchant_id": merchant_id, **data}


def check_card_velocity(card_last4: str) -> dict:
    """Check how many transactions this card made today vs usual average."""
    data = CARD_VELOCITY_DB.get(card_last4, {
        "transactions_today": 0,
        "usual_daily_avg": 1,
        "last_location": "unknown"
    })
    velocity_ratio = data["transactions_today"] / max(data["usual_daily_avg"], 1)
    return {
        "card_last4": card_last4,
        **data,
        "velocity_ratio": round(velocity_ratio, 1),
        "high_velocity": velocity_ratio > 3
    }


def check_location_risk(location: str) -> dict:
    """Check if a transaction location is considered risky."""
    key = location.lower().strip()
    data = LOCATION_RISK_DB.get(key, {
        "risk": "medium",
        "reason": "Location not in known safe list"
    })
    return {"location": location, **data}


def build_agent() -> LlmAgent:
    return LlmAgent(
        model="gemini-2.0-flash",
        name="pine_fraud_analyst",
        description="Fraud analyst agent for Pine Labs payment transactions",
        instruction="""You are an expert payment fraud analyst at Pine Labs.

When given a flagged transaction, you MUST:
1. Call check_merchant_risk to assess the merchant
2. Call check_card_velocity to check unusual card activity
3. Call check_location_risk to evaluate the transaction location
4. Based on ALL tool results, write a clear 3-sentence analysis:
   - Sentence 1: What the tools revealed about this transaction
   - Sentence 2: What fraud pattern this matches
   - Sentence 3: Your specific recommendation

Always use all three tools before giving your final answer.
Be concise and professional.""",
        tools=[check_merchant_risk, check_card_velocity, check_location_risk],
    )


async def explain_anomaly_async(txn: Transaction, result: AnomalyResult) -> str:
    if not result.is_anomaly:
        return "Transaction appears normal. No further analysis needed."

    try:
        session_service = InMemorySessionService()
        agent = build_agent()
        runner = Runner(
            agent=agent,
            app_name="pine_anomaly_detector",
            session_service=session_service
        )

        session = await session_service.create_session(
            app_name="pine_anomaly_detector",
            user_id="system",
        )

        prompt = f"""Analyze this flagged payment transaction:
- Transaction ID: {txn.transaction_id}
- Amount: ₹{txn.amount:,.0f} {txn.currency}
- Merchant ID: {txn.merchant_id}
- Location: {txn.location}
- Card last 4 digits: {txn.card_last4}
- Timestamp: {txn.timestamp}

Rule-based flags already raised:
{chr(10).join(f"- {r}" for r in result.reasons)}
Risk score from rules: {result.risk_score}/1.0"""

        message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=prompt)]
        )

        final_text = ""
        async for event in runner.run_async(
            user_id="system",
            session_id=session.id,
            new_message=message
        ):
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        final_text += part.text

        return final_text.strip() if final_text else "Agent completed — no response generated."

    except Exception as e:
        return f"AI explanation unavailable: {str(e)}"


def explain_anomaly(txn: Transaction, result: AnomalyResult) -> str:
    return asyncio.run(explain_anomaly_async(txn, result))