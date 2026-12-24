from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import get_conn, update_order_evidence

router = APIRouter()

@router.get("/pay/{order_id}", response_class=HTMLResponse)
def upi_payment_page(order_id: int, upi_id: str = "gksindustries@upi"):
    conn = get_conn()
    row = conn.execute("SELECT id, item_or_service, qty, amount_inr, party_name, status FROM gv_sector_ops WHERE id=?", (order_id,)).fetchone()
    conn.close()
    if not row:
        return HTMLResponse("<h3>Order Not Found</h3>", status_code=404)

    oid, title, qty, total, party, status = row
    upi_link = f"upi://pay?pa={upi_id}&pn=GKS%20Industries%20NEXORA&am={total}&cu=INR&tn=Order-{oid}"

    html = f"""<!DOCTYPE html>
<html>
<head><title>Pay Order #{oid} | NEXORA</title>
<style>
    body {{ font-family: 'Segoe UI', sans-serif; background: #090d16; color: #f1f5f9; padding: 30px; }}
    .card {{ max-width: 450px; margin: auto; background: #111827; padding: 25px; border-radius: 10px; border: 1px solid #10b981; }}
    input {{ width: 94%; padding: 10px; margin: 10px 0; border-radius: 6px; border: 1px solid #374151; background: #090d16; color: white; }}
    button {{ width: 100%; padding: 12px; background: #10b981; color: white; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; }}
</style></head>
<body>
<div class="card">
    <h2 style="margin-top:0; color:#34d399;">NEXORA Verified UPI Checkout</h2>
    <p><strong>Order #{oid}:</strong> {title} (x{qty})<br>
       <strong>Customer:</strong> {party}<br>
       <strong>Payable Amount:</strong> <span style="font-size:20px; color:#fbbf24;">₹{total:,.2f}</span></p>
    <div style="background:#1e293b; padding:12px; border-radius:6px; margin-bottom:15px; font-size:13px;">
        <strong>Pay via Any UPI App:</strong><br>
        UPI ID: <code style="color:#34d399;">{upi_id}</code><br>
        <a href="{upi_link}" style="color:#60a5fa; display:inline-block; margin-top:6px;">Open UPI App Directly &rarr;</a>
    </div>
    <form method="post" action="/pay/{oid}/confirm">
        <label>Enter 12-Digit UPI UTR / Reference Number:</label>
        <input type="text" name="utr_number" placeholder="e.g. 634912849201" required minlength="8">
        <button type="submit">Submit Payment Proof</button>
    </form>
    <p style="margin-top:15px; font-size:12px;"><a href="/invoice/{oid}" style="color:#fbbf24;">View Tax Invoice &rarr;</a></p>
</div>
</body></html>"""
    return HTMLResponse(html)

@router.post("/pay/{order_id}/confirm")
def confirm_upi_payment(order_id: int, utr_number: str = Form(...)):
    update_order_evidence(order_id, "PAYMENT_VERIFICATION_PENDING", f"UPI UTR Submitted: {utr_number.strip()}", "CUSTOMER_UPI")
    return RedirectResponse(url=f"/?msg=Payment+UTR+{utr_number.strip()}+Submitted+for+Order+%23{order_id}", status_code=303)
