import os
import time
import uuid
from fastapi import APIRouter, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from nexora_backend import get_conn, log_audit, issue_digital_entitlement

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def home_storefront(request: Request, q: str = "", category: str = ""):
    conn = get_conn()
    query = "SELECT * FROM nexora_products WHERE moderation_status='APPROVED'"
    params = []

    if q:
        query += " AND (title LIKE ? OR description LIKE ? OR category LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])
    if category:
        query += " AND category=?"
        params.append(category)

    products = [dict(r) for r in conn.execute(query, params).fetchall()]
    conn.close()

    return templates.TemplateResponse("storefront.html", {
        "request": request,
        "products": products,
        "search_query": q,
        "selected_category": category
    })

@router.post("/buy-now")
async def instant_checkout(product_id: int = Form(...), customer_email: str = Form(...)):
    conn = get_conn()
    prod = conn.execute("SELECT * FROM nexora_products WHERE id=?", (product_id,)).fetchone()
    if not prod:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")

    order_ref = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    idemp_key = f"IDEMP-{uuid.uuid4().hex[:12]}"
    now = time.strftime("%Y-%m-%d %H:%M:%S")

    platform_fee = round(prod["price_inr"] * 0.20, 2) if prod["vendor_id"] != "GKS_OFFICIAL" else prod["price_inr"]
    seller_net = round(prod["price_inr"] - platform_fee, 2)

    conn.execute("""
        INSERT INTO orders (order_ref, idempotency_key, customer_email, product_id, amount_inr, platform_fee_inr, seller_net_inr, payment_status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'VERIFIED', ?)
    """, (order_ref, idemp_key, customer_email, product_id, prod["price_inr"], platform_fee, seller_net, now))

    conn.execute("UPDATE nexora_products SET downloads = downloads + 1 WHERE id=?", (product_id,))
    conn.commit()
    conn.close()

    issue_digital_entitlement(order_ref)
    log_audit("STOREFRONT", "INSTANT_PURCHASE", order_ref, f"{customer_email} bought {prod['title']}")

    return {
        "status": "SUCCESS",
        "order_ref": order_ref,
        "message": f"Order confirmed! Check My Library (/library?email={customer_email}) for instant download & license key."
    }

@router.get("/download/{token}")
async def secure_file_download(token: str):
    conn = get_conn()
    ent = conn.execute("SELECT * FROM entitlements WHERE download_token=? AND status='ACTIVE'", (token,)).fetchone()
    if not ent:
        conn.close()
        raise HTTPException(status_code=403, detail="Invalid or expired download link.")

    prod = conn.execute("SELECT * FROM nexora_products WHERE id=?", (ent["product_id"],)).fetchone()
    conn.execute("UPDATE entitlements SET download_count = download_count + 1 WHERE id=?", (ent["id"],))
    conn.commit()
    conn.close()

    file_path = prod["file_path"]
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Digital file not found on server storage.")

    return FileResponse(path=file_path, filename=os.path.basename(file_path), media_type="application/octet-stream")
