from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class PromptRequest(BaseModel):
    prompt_spec: str
    app_type: str = "Web App/SaaS"

def calculate_ai_quote(prompt_spec: str, app_type: str = "Web App/SaaS") -> dict:
    """Prompt ki complexity padhkar INR/USD price aur build time calculate karta hai."""
    text = prompt_spec.lower()
    base_price = 1999.0
    eta_minutes = 3

    # Complexity keywords check
    if any(k in text for k in ["payment", "razorpay", "upi", "stripe", "wallet"]):
        base_price += 1000.0
        eta_minutes += 1
    if any(k in text for k in ["ai", "chatbot", "agent", "llm", "gpt", "voice"]):
        base_price += 1500.0
        eta_minutes += 2
    if any(k in text for k in ["erp", "crm", "dashboard", "admin", "multi-vendor"]):
        base_price += 2000.0
        eta_minutes += 2
    if len(prompt_spec) > 250:
        base_price += 800.0
        eta_minutes += 1

    usd_price = round(base_price / 84.0, 2)
    return {
        "status": "SUCCESS",
        "app_type": app_type,
        "estimated_inr": base_price,
        "estimated_usd": usd_price,
        "estimated_build_time": f"{eta_minutes}m 30s",
        "complexity_level": "ENTERPRISE" if base_price >= 4500 else "STANDARD"
    }

@router.post("/estimate-price")
async def estimate_price_api(req: PromptRequest):
    return calculate_ai_quote(req.prompt_spec, req.app_type)
