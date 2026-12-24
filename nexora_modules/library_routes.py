from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from nexora_backend import get_conn

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def client_library_view(request: Request, email: str = ""):
    conn = get_conn()
    entitlements = []
    factory_jobs = []
    wallet = {"credit_balance": 0.0, "total_spent": 0.0, "referral_code": "N/A"}

    if email:
        rows = conn.execute("""
            SELECT e.*, p.title, p.category, p.product_type
            FROM entitlements e
            JOIN nexora_products p ON e.product_id = p.id
            WHERE e.customer_email = ?
            ORDER BY e.id DESC
        """, (email,)).fetchall()
        entitlements = [dict(r) for r in rows]

        jobs = conn.execute("""
            SELECT * FROM nexora_factory_jobs
            WHERE client_email = ?
            ORDER BY created_at DESC
        """, (email,)).fetchall()
        factory_jobs = [dict(j) for j in jobs]

        w_row = conn.execute("SELECT * FROM nexora_wallets WHERE user_email = ?", (email,)).fetchone()
        if w_row:
            wallet = dict(w_row)

    conn.close()

    # Agar library.html template nahi bana hai to JSON fallback dega
    try:
        return templates.TemplateResponse("library.html", {
            "request": request,
            "email": email,
            "entitlements": entitlements,
            "factory_jobs": factory_jobs,
            "wallet": wallet
        })
    except Exception:
        return JSONResponse({
            "client_email": email,
            "wallet": wallet,
            "purchased_assets": entitlements,
            "custom_ai_builds": factory_jobs
        })
