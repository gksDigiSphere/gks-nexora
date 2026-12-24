from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import place_nexora_order, get_conn, update_order_evidence

router = APIRouter()

@router.post("/cod-order")
def place_cod_order(
    sku: str = Form(...),
    party_name: str = Form(...),
    mobile: str = Form(...),
    address: str = Form(...),
    qty: int = Form(1),
    payment_mode: str = Form("COD")
):
    full_party = f"{party_name.strip()} | Mob: {mobile.strip()} | Addr: {address.strip()}"
    ok, msg = place_nexora_order(sku, "E-Commerce Order", qty, full_party, 0.0)
    if not ok:
        return RedirectResponse(url=f"/?msg={msg}", status_code=303)

    conn = get_conn()
    row = conn.execute("SELECT id FROM gv_sector_ops ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    oid = row[0] if row else 1

    if payment_mode == "COD":
        update_order_evidence(oid, "COD_CONFIRMED", "Cash on Delivery", "CUSTOMER_COD")
        return RedirectResponse(url=f"/order-success/{oid}?mode=COD", status_code=303)

    update_order_evidence(oid, "AWAITING_UPI", "Online UPI", "CUSTOMER_UPI")
    return RedirectResponse(url=f"/pay/{oid}", status_code=303)

@router.get("/order-success/{order_id}", response_class=HTMLResponse)
def order_success(order_id: int, mode: str = "COD"):
    conn = get_conn()
    row = conn.execute(
        "SELECT id, item_or_service, qty, amount_inr, party_name FROM gv_sector_ops WHERE id=?",
        (order_id,)
    ).fetchone()
    conn.close()
    if not row:
        return HTMLResponse("<h3>Order Not Found</h3>", status_code=404)

    oid, title, qty, total, party = row
    return HTMLResponse(f"""
    <body style="background:#090d16;color:#fff;font-family:sans-serif;padding:40px">
        <div style="max-width:500px;margin:auto;background:#111827;padding:25px;border-radius:10px;border:2px solid #10b981">
            <h2 style="color:#34d399">Order Confirmed!</h2>
            <p>
                <b>Order ID:</b> #NEX-{oid}<br>
                <b>Item:</b> {title} (x{qty})<br>
                <b>Payment Mode:</b> {mode}<br>
                <b>Total Amount:</b> Rs.{total}<br>
                <b>Delivery Details:</b> {party}
            </p>
            <a href="/invoice/{oid}" style="display:block;text-align:center;background:#f59e0b;color:#000;padding:12px;border-radius:6px;text-decoration:none;font-weight:bold">Download GST Invoice</a>
            <br>
            <a href="/" style="display:block;text-align:center;color:#fbbf24">Back to Store</a>
        </div>
    </body>
    """)
