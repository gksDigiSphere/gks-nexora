from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import place_nexora_order, get_conn, update_order_evidence

router = APIRouter()

# डेटाबेस में प्रोडक्ट इमेज और ट्रैकिंग कॉलम जोड़ना
def init_advanced_db():
    conn = get_conn()
    try:
        conn.execute("ALTER TABLE gv_inventory ADD COLUMN image_url TEXT DEFAULT 'https://unsplash.com'")
    except Exception:
        pass
    try:
        conn.execute("ALTER TABLE gv_sector_ops ADD COLUMN tracking_status TEXT DEFAULT 'Order Confirmed - Preparing for Dispatch'")
    except Exception:
        pass
    conn.commit()
    conn.close()

init_advanced_db()

@router.post("/checkout-cart")
async def checkout_cart(request: Request):
    form = await request.form()
    party_name = str(form.get("party_name", "")).strip()
    mobile = str(form.get("mobile", "")).strip()
    address = str(form.get("address", "")).strip()
    payment_mode = str(form.get("payment_mode", "COD")).strip()
    cart_items = str(form.get("cart_data", "")).strip()  # format: sku:qty,sku:qty

    if not cart_items:
        return RedirectResponse(url="/?msg=Your+cart+is+empty", status_code=303)

    full_party = f"{party_name} | Mob: {mobile} | Addr: {address}"
    order_ids = []

    for entry in cart_items.split(","):
        if ":" in entry:
            sku, q = entry.split(":")
            ok, _ = place_nexora_order(sku, "E-Commerce Cart Order", int(q), full_party, 0.0)
            if ok:
                conn = get_conn()
                row = conn.execute("SELECT id FROM gv_sector_ops ORDER BY id DESC LIMIT 1").fetchone()
                conn.close()
                if row:
                    oid = row[0]
                    order_ids.append(str(oid))
                    mode_tag = "COD_CONFIRMED" if payment_mode == "COD" else "AWAITING_UPI"
                    update_order_evidence(oid, mode_tag, f"Cart Checkout ({payment_mode})", f"CUSTOMER_{payment_mode}")

    if not order_ids:
        return RedirectResponse(url="/?msg=Order+failed+check+stock", status_code=303)

    ids_str = ",".join(order_ids)
    return RedirectResponse(url=f"/track?mobile={mobile}&new_orders={ids_str}", status_code=303)

@router.get("/track", response_class=HTMLResponse)
def track_orders(mobile: str = "", new_orders: str = ""):
    conn = get_conn()
    orders = []
    if mobile.strip():
        orders = conn.execute(
            "SELECT id, item_or_service, qty, amount_inr, status, tracking_status, party_name FROM gv_sector_ops WHERE party_name LIKE ? ORDER BY id DESC",
            (f"%{mobile.strip()}%",)
        ).fetchall()
    conn.close()

    rows_html = ""
    for o in orders:
        rows_html += f"""
        <div style="background:#111827;border:1px solid #1f2937;padding:18px;border-radius:10px;margin-bottom:15px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <strong style="color:#fbbf24;font-size:18px;">Order #NEX-{o[0]}</strong>
                <span style="background:#064e3b;color:#6ee7b7;padding:4px 10px;border-radius:5px;font-size:12px;">{o[5] or o[4]}</span>
            </div>
            <p style="margin:8px 0;color:#e5e7eb;"><b>Item:</b> {o[1]} (Qty: {o[2]}) | <b>Total:</b> ₹{o[3]:,.2f}</p>
            <small style="color:#9ca3af;">{o[6]}</small><br><br>
            <a href="/invoice/{o[0]}" style="background:#f59e0b;color:#090d16;padding:6px 12px;border-radius:5px;text-decoration:none;font-weight:bold;font-size:13px;">Download GST Invoice</a>
        </div>
        """

    banner = f"<div style='background:#064e3b;color:#6ee7b7;padding:12px;border-radius:8px;margin-bottom:15px;'>🎉 Order Placed Successfully! Order ID(s): #NEX-{new_orders}</div>" if new_orders else ""

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>Track Your Order | NEXORA</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
        <div style="max-width:700px;margin:auto;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
                <h2 style="margin:0;color:#fbbf24;">📦 Track Your NEXORA Orders</h2>
                <a href="/" style="color:#34d399;text-decoration:none;">← Back to Store</a>
            </div>
            {banner}
            <form method="get" action="/track" style="display:flex;gap:10px;margin-bottom:25px;">
                <input type="text" name="mobile" value="{mobile}" placeholder="Enter 10-digit Mobile Number..." required style="flex:1;padding:12px;border-radius:6px;border:1px solid #374151;background:#111827;color:white;">
                <button type="submit" style="padding:12px 20px;background:#f59e0b;color:#090d16;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Track Order</button>
            </form>
            {rows_html if rows_html else ('<p style="color:#9ca3af;">No orders found for this mobile number.</p>' if mobile else '')}
        </div>
    </body>
    </html>
    """)
