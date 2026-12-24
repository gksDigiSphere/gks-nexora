from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from nexora_backend import get_conn

router = APIRouter()

@router.get("/invoice/{order_id}", response_class=HTMLResponse)
def generate_invoice(order_id: int):
    conn = get_conn()
    row = conn.execute(
        "SELECT id, sector_name, op_mode, item_or_service, sector_spec, qty, amount_inr, party_name, status, tracking_evidence, created_at FROM gv_sector_ops WHERE id=?",
        (order_id,)
    ).fetchone()
    conn.close()
    if not row:
        return HTMLResponse("<h3>Invoice Not Found (Place an order first)</h3>", status_code=404)

    oid, sector, mode, title, spec, qty, total, party, status, evidence, created_at = row
    base_amt = round(total / 1.18, 2)
    gst_amt = round(total - base_amt, 2)

    html = f"""<!DOCTYPE html>
<html>
<head><title>Invoice #NEX-{oid}</title>
<style>
    body {{ font-family: Arial, sans-serif; padding: 30px; color: #111; max-width: 750px; margin: auto; }}
    .box {{ border: 1px solid #ccc; padding: 25px; border-radius: 8px; }}
    .header {{ display: flex; justify-content: space-between; border-bottom: 2px solid #111; padding-bottom: 12px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
    th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
    th {{ background: #f4f4f4; }}
    .btn {{ background: #111; color: #fff; padding: 10px 18px; border: none; cursor: pointer; margin-top: 15px; }}
    @media print {{ .btn {{ display: none; }} }}
</style></head>
<body>
<div class="box">
    <div class="header">
        <div>
            <h2 style="margin:0;">NEXORA</h2>
            <small>An E-Commerce Business Unit of <strong>GKS Industries</strong></small><br>
            <small>Araria, Bihar, India | Authorized Tax Invoice</small>
        </div>
        <div style="text-align:right;">
            <strong>Invoice No:</strong> NEX-INV-{oid:04d}<br>
            <strong>Date:</strong> {created_at}<br>
            <strong>Status:</strong> {status}
        </div>
    </div>
    <p><strong>Billed To:</strong> {party}<br>
       <strong>Order Mode:</strong> {mode} ({sector})<br>
       <strong>Fulfilment Evidence:</strong> {evidence}</p>
    <table>
        <thead><tr><th>Item</th><th>Specs</th><th>Qty</th><th>Taxable</th><th>GST (18%)</th><th>Total (INR)</th></tr></thead>
        <tbody>
            <tr>
                <td>{title}</td>
                <td>{spec}</td>
                <td>{qty}</td>
                <td>₹{base_amt:,.2f}</td>
                <td>₹{gst_amt:,.2f}</td>
                <td><strong>₹{total:,.2f}</strong></td>
            </tr>
        </tbody>
    </table>
    <p style="text-align:right; font-size:18px; margin-top:15px;"><strong>Grand Total: ₹{total:,.2f}</strong></p>
    <button class="btn" onclick="window.print()">Print / Save as PDF</button>
</div>
</body></html>"""
    return HTMLResponse(html)
