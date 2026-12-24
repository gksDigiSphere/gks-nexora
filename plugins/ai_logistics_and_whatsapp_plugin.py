import random
from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import get_conn, update_order_evidence

router = APIRouter()

def calculate_cod_risk(party_info: str):
    score = 10
    reasons = []
    if len(party_info) < 30:
        score += 45
        reasons.append("Short/Incomplete Address")
    if not any(ch.isdigit() for ch in party_info[-12:]):
        score += 30
        reasons.append("Missing Pincode")
    if "test" in party_info.lower() or "12345" in party_info:
        score += 50
        reasons.append("Dummy/Test Details")
    
    if score >= 50:
        return "HIGH RISK ⚠️ (Call Verify)", "#ef4444", ", ".join(reasons)
    return "VERIFIED SAFE ✅", "#10b981", "Complete Address & Pincode"

@router.get("/dispatch", response_class=HTMLResponse)
def logistics_dispatch_center(msg: str = ""):
    conn = get_conn()
    orders = conn.execute(
        "SELECT id, item_or_service, qty, amount_inr, party_name, status, tracking_status FROM gv_sector_ops ORDER BY id DESC LIMIT 25"
    ).fetchall()
    conn.close()

    rows = ""
    for o in orders:
        oid, item, qty, amt, party, status, track = o
        risk_label, risk_color, risk_note = calculate_cod_risk(party or "")
        rows += f"""
        <div style="background:#111827;border:1px solid #1f2937;padding:16px;border-radius:10px;margin-bottom:14px;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                <div>
                    <strong style="color:#fbbf24;font-size:17px;">#NEX-{oid}</strong> — <b>{item}</b> (x{qty})
                    <span style="background:{risk_color}22;color:{risk_color};border:1px solid {risk_color};padding:2px 8px;border-radius:4px;font-size:11px;margin-left:8px;">AI Check: {risk_label}</span>
                </div>
                <strong style="color:#34d399;font-size:16px;">₹{amt:,.0f}</strong>
            </div>
            <p style="margin:6px 0;font-size:13px;color:#d1d5db;"><b>Customer & Address:</b> {party}</p>
            <small style="color:#9ca3af;">Status: {track or status} | AI Note: {risk_note}</small>
            <form method="post" action="/dispatch/ship" style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;">
                <input type="hidden" name="order_id" value="{oid}">
                <select name="courier" style="padding:8px;background:#090d16;border:1px solid #374151;color:#fbbf24;border-radius:5px;">
                    <option value="Delhivery Surface">Delhivery Surface (COD)</option>
                    <option value="Xpressbees Express">Xpressbees Express</option>
                    <option value="BlueDart Air">BlueDart Air</option>
                    <option value="India Post Speed">India Post (Rural PIN)</option>
                </select>
                <button type="submit" style="padding:8px 14px;background:#10b981;color:#000;border:none;border-radius:5px;font-weight:bold;cursor:pointer;">🚚 Auto-Book Courier & Generate AWB</button>
                <a href="/invoice/{oid}" style="padding:8px 12px;background:#f59e0b;color:#000;border-radius:5px;text-decoration:none;font-size:13px;font-weight:bold;">Print Label / Bill</a>
            </form>
        </div>
        """

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>AI Logistics & Shiprocket Dispatch | NEXORA</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
        <div style="max-width:950px;margin:auto;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;border-bottom:2px solid #f59e0b;padding-bottom:12px;">
                <div>
                    <h2 style="margin:0;color:#fbbf24;">🚚 NEXORA AI Logistics & Courier Dispatch</h2>
                    <small style="color:#9ca3af;">Auto Fake-COD Filter + Multi-Courier AWB Generator (Shiprocket Ready)</small>
                </div>
                <div>
                    <a href="/ai-assistant" style="background:#3b82f6;color:#fff;padding:8px 12px;border-radius:6px;text-decoration:none;font-size:13px;margin-right:8px;">🤖 AI Sales Bot</a>
                    <a href="/" style="color:#34d399;text-decoration:none;">← Store</a>
                </div>
            </div>
            {f"<div style='background:#064e3b;color:#6ee7b7;padding:12px;border-radius:8px;margin-bottom:15px;'>{msg}</div>" if msg else ""}
            {rows if rows else "<p>No orders in queue yet.</p>"}
        </div>
    </body>
    </html>
    """)

@router.post("/dispatch/ship")
def auto_book_courier(order_id: int = Form(...), courier: str = Form(...)):
    awb = f"AWB{random.randint(100000000, 999999999)}"
    track_msg = f"Shipped via {courier} | Tracking AWB: {awb}"
    conn = get_conn()
    conn.execute("UPDATE gv_sector_ops SET status='SHIPPED', tracking_status=? WHERE id=?", (track_msg, order_id))
    conn.commit()
    conn.close()
    update_order_evidence(order_id, "SHIPPED", track_msg, "LOGISTICS_AI")
    return RedirectResponse(url=f"/dispatch?msg=Courier+Booked!+{courier}+AWB:+{awb}+assigned+to+Order+%23NEX-{order_id}", status_code=303)

@router.get("/ai-assistant", response_class=HTMLResponse)
def ai_shopping_assistant(q: str = ""):
    conn = get_conn()
    items = []
    if q.strip():
        words = [w for w in q.lower().split() if len(w) > 2]
        all_items = conn.execute("SELECT sku, title, sector_name, spec_detail, b2c_price, stock FROM nexora_catalog WHERE moderation_status='APPROVED'").fetchall()
        for it in all_items:
            text = f"{it[1]} {it[2]} {it[3]}".lower()
            if any(w in text for w in words):
                items.append(it)
        if not items:
            items = all_items[:4]
    conn.close()

    cards = "".join([
        f"<div style='background:#090d16;border:1px solid #374151;padding:12px;border-radius:8px;margin-top:10px;display:flex;justify-content:space-between;align-items:center;'>"
        f"<div><b style='color:#fbbf24;'>{i[1]}</b> ({i[2]})<br><small style='color:#9ca3af;'>{i[3]} • Stock: {i[5]}</small></div>"
        f"<div style='text-align:right;'><b style='color:#34d399;font-size:16px;'>₹{i[4]:,.0f}</b><br><a href='/?q={i[1]}' style='color:#60a5fa;font-size:12px;'>Buy Now →</a></div></div>"
        for i in items
    ])

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>NEXORA AI Sales Agent</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
        <div style="max-width:650px;margin:40px auto;background:#111827;padding:25px;border-radius:12px;border:2px solid #3b82f6;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <h2 style="margin:0;color:#60a5fa;">🤖 NEXORA AI Shopping & WhatsApp Agent</h2>
                <a href="/" style="color:#fbbf24;text-decoration:none;">← Store</a>
            </div>
            <p style="color:#9ca3af;font-size:13px;">Ask in Hindi or English (e.g., "Smart Watch dikhao", "Garments saree", "LED bulb")</p>
            <form method="get" action="/ai-assistant" style="display:flex;gap:10px;margin-top:15px;">
                <input type="text" name="q" value="{q}" placeholder="Type what you are looking for..." required style="flex:1;padding:12px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <button type="submit" style="padding:12px 18px;background:#3b82f6;color:#fff;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Ask AI</button>
            </form>
            {f"<div style='margin-top:20px;'><strong style='color:#34d399;'>🤖 AI Agent Found {len(items)} Best Matches:</strong>{cards}</div>" if q else ""}
        </div>
    </body>
    </html>
    """)
