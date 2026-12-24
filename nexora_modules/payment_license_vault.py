import hashlib
import uuid
import time
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from nexora_backend import get_conn, log_audit, is_kill_switch_on

router = APIRouter()

class PaymentVerifyRequest(BaseModel):
    ticket_id: str
    client_email: str
    amount_inr: float
    payment_method: str = "UPI_AUTO"
    transaction_ref: str

def create_sha256_license(client_email: str, ticket_id: str) -> str:
    raw = f"{client_email}:{ticket_id}:{uuid.uuid4()}"
    digest = hashlib.sha256(raw.encode()).hexdigest().upper()
    return f"NXA-{digest[:4]}-{digest[4:8]}-{digest[8:12]}"

@router.post("/verify-and-unlock")
async def verify_payment_and_issue_license(req: PaymentVerifyRequest):
    if is_kill_switch_on("PAUSE_PAYMENTS"):
        raise HTTPException(status_code=503, detail="Payments are temporarily paused by CEO Command.")

    conn = get_conn()
    cur = conn.cursor()

    # Check if license already issued for this ticket
    existing = cur.execute("SELECT * FROM nexora_licenses WHERE ticket_id=?", (req.ticket_id,)).fetchone()
    if existing:
        conn.close()
        return {"status": "ALREADY_VERIFIED", "license_key": existing["license_key"], "sandbox_url": existing["sandbox_url"]}

    # Generate SHA-256 License & Sandbox URL
    license_key = create_sha256_license(req.client_email, req.ticket_id)
    sandbox_url = f"/sandbox/live/{req.ticket_id}"
    now = time.strftime("%Y-%m-%d %H:%M:%S")

    # Lock License in Vault
    cur.execute("""
        INSERT INTO nexora_licenses (license_key, ticket_id, client_email, sandbox_url, is_active, created_at)
        VALUES (?, ?, ?, ?, 1, ?)
    """, (license_key, req.ticket_id, req.client_email, sandbox_url, now))

    # Update Factory Job Status if exists
    cur.execute("""
        UPDATE nexora_factory_jobs
        SET license_key=?, status='PAID_&_QUEUED'
        WHERE ticket_id=?
    """, (license_key, req.ticket_id))

    # Add 5% Loyalty Cashback to Nexora Credit Wallet
    cashback = round(req.amount_inr * 0.05, 2)
    cur.execute("""
        INSERT INTO nexora_wallets (user_email, credit_balance, total_spent, referral_code)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_email) DO UPDATE SET
            credit_balance = credit_balance + excluded.credit_balance,
            total_spent = total_spent + excluded.total_spent
    """, (req.client_email, cashback, req.amount_inr, f"GKS-{uuid.uuid4().hex[:6].upper()}"))

    conn.commit()
    conn.close()

    log_audit("PAYMENT_VAULT", "LICENSE_LOCKED", req.ticket_id, f"Issued {license_key} + ₹{cashback} wallet cashback")

    return {
        "status": "VERIFIED",
        "ticket_id": req.ticket_id,
        "license_key": license_key,
        "sandbox_url": sandbox_url,
        "wallet_cashback_inr": cashback
    }

@router.get("/verify-license/{license_key}")
async def check_license_validity(license_key: str):
    conn = get_conn()
    row = conn.execute("SELECT * FROM nexora_licenses WHERE license_key=? AND is_active=1", (license_key,)).fetchone()
    conn.close()
    if not row:
        return {"valid": False, "message": "Invalid or revoked license key."}
    return {"valid": True, "ticket_id": row["ticket_id"], "client_email": row["client_email"], "sandbox_url": row["sandbox_url"]}
