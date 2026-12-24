import os
import sqlite3
import requests
import uvicorn
from datetime import datetime
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

DB = os.path.expanduser("~/OneDrive/Desktop/GKS Industries/gks_industries_real.db")
app = FastAPI(title="GKS Industries Unified Real-World Hub")

def get_db():
    return sqlite3.connect(DB)

def get_key(provider_name: str):
    c = get_db()
    row = c.execute("SELECT raw_key FROM gks_api_vault WHERE provider LIKE ?", (f"%{provider_name}%",)).fetchone()
    c.close()
    return row[0].strip() if row and row[0] else ""

def init_hub():
    c = get_db()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS gks_api_vault (
        provider TEXT PRIMARY KEY, raw_key TEXT, key_masked TEXT, status TEXT
    );
    CREATE TABLE IF NOT EXISTS nexora_catalog (
        sku TEXT PRIMARY KEY, name TEXT, category TEXT, b2c_price REAL, stock INTEGER, status TEXT, ai_desc TEXT
    );
    CREATE TABLE IF NOT EXISTS gks_real_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT, order_ref TEXT, customer_name TEXT, customer_phone TEXT,
        shipping_address TEXT, sku TEXT, amount_inr REAL, payment_id TEXT,
        courier_name TEXT, awb_code TEXT, status TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS gks_agency_projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT, client_name TEXT, service_type TEXT,
        deal_value REAL, paid_amount REAL, status TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS gks_mfg_batches (
        id INTEGER PRIMARY KEY AUTOINCREMENT, batch_code TEXT, product_name TEXT,
        units_produced INTEGER, unit_cost REAL, qa_status TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS cashbook_ledger (
        id INTEGER PRIMARY KEY AUTOINCREMENT, wing TEXT, tx_type TEXT, amount_inr REAL, description TEXT, created_at TEXT
    );
    """)
    c.commit()
    c.close()

init_hub()
@app.get("/", response_class=HTMLResponse)
def public_store(msg: str = "", ai_ans: str = ""):
    c = get_db()
    items = c.execute("SELECT sku, name, b2c_price, stock, COALESCE(ai_desc,'Verified GKS Product') FROM nexora_catalog WHERE status='LIVE'").fetchall()
    rzp_id = get_key("Razorpay Key ID")
    c.close()

    alert = f"<div style='background:#064E3B;color:#6EE7B7;padding:12px;text-align:center;font-weight:bold'>{msg}</div>" if msg else ""
    ai_box = f"<div style='background:#1E293B;border-left:4px solid #00F0FF;padding:10px;margin-top:10px;border-radius:6px;font-size:13px'><b>GKS AI Assistant:</b> {ai_ans}</div>" if ai_ans else ""

    cards = "".join([
        f"<div style='background:#12151E;border:1px solid #1E293B;padding:18px;border-radius:12px'>"
        f"<small style='color:#00F0FF'>{i[0]} • Stock: {i[3]}</small><h3 style='margin:6px 0'>{i[1]}</h3>"
        f"<p style='color:#94A3B8;font-size:12px;min-height:36px'>{i[4]}</p>"
        f"<p style='color:#F5B041;font-size:20px;font-weight:bold'>Rs.{i[2]:,.0f}</p>"
        f"<form method='post' action='/order/submit'>"
        f"<input type='hidden' name='sku' value='{i[0]}'><input type='hidden' name='price' value='{i[2]}'>"
        f"<input name='cname' placeholder='Full Name' required style='width:100%;padding:8px;margin-bottom:6px;background:#090A0F;border:1px solid #334155;color:#fff;border-radius:6px;box-sizing:border-box'>"
        f"<input name='cphone' placeholder='WhatsApp Mobile Number' required style='width:100%;padding:8px;margin-bottom:6px;background:#090A0F;border:1px solid #334155;color:#fff;border-radius:6px;box-sizing:border-box'>"
        f"<input name='caddr' placeholder='Full Address & Pincode' required style='width:100%;padding:8px;margin-bottom:8px;background:#090A0F;border:1px solid #334155;color:#fff;border-radius:6px;box-sizing:border-box'>"
        f"<button style='width:100%;background:#F5B041;color:#090A0F;border:none;padding:10px;border-radius:6px;font-weight:bold;cursor:pointer'>{'Pay Online (Razorpay Live)' if rzp_id else 'Place Confirmed Order'}</button>"
        f"</form></div>"
        for i in items
    ]) or "<p style='color:#94A3B8'>Store is ready. Add your first real product from the CEO Hub.</p>"

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><title>NEXRON | GKS Global Ventures</title></head>
    <body style='font-family:Segoe UI,sans-serif;background:#090A0F;color:#F1F5F9;margin:0'>
    <div style='background:#12151E;padding:16px 28px;border-bottom:1px solid #1E293B;display:flex;justify-content:space-between;align-items:center'>
      <div><b style='color:#F5B041;font-size:22px'>NEXRON</b> <span style='color:#00F0FF;font-size:12px'>BY GKS INDUSTRIES</span></div>
      <span style='color:#10B981;font-size:13px'>Official Storefront</span>
    </div>{alert}
    <div style='max-width:1200px;margin:20px auto;padding:0 20px'>
      <div style='background:#12151E;border:1px solid #1E293B;padding:14px;border-radius:12px;margin-bottom:20px'>
        <form method='post' action='/store/ask-ai' style='display:flex;gap:8px'>
          <input name='q' placeholder='Ask GKS Live AI Assistant about products, delivery, or bulk orders...' required style='flex:1;padding:10px;background:#090A0F;border:1px solid #334155;color:#fff;border-radius:6px'>
          <button style='background:#00F0FF;color:#090A0F;border:none;padding:10px 18px;border-radius:6px;font-weight:bold;cursor:pointer'>Ask Live AI</button>
        </form>{ai_box}
      </div>
      <div style='display:grid;grid-template-columns:repeat(3,1fr);gap:16px'>{cards}</div>
    </div></body></html>"""

@app.post("/store/ask-ai")
def store_ask_ai(q: str = Form(...)):
    gem = get_key("Gemini")
    if not gem:
        return RedirectResponse("/?ai_ans=Connect+Gemini+API+Key+in+CEO+Vault+for+live+AI+answers.", status_code=303)
    try:
        r = requests.post(
            f"https://googleapis.com{gem}",
            json={"contents": [{"parts": [{"text": f"You are NEXRON Official Store Assistant by GKS Industries. Reply clearly in 2 short sentences: {q}"}]}]},
            timeout=10
        )
        ans = r.json()["candidates"][0]["content"]["parts"][0]["text"].replace("\n", " ")[:280]
    except Exception as e:
        ans = f"AI Error: {str(e)[:80]}"
    return RedirectResponse(f"/?ai_ans={requests.utils.quote(ans)}", status_code=303)

@app.post("/order/submit")
def submit_order(sku: str = Form(...), price: float = Form(...), cname: str = Form(...), cphone: str = Form(...), caddr: str = Form(...)):
    c = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    ref = f"GKS-{datetime.now().strftime('%y%m%d%H%M%S')}"
    rzp_id = get_key("Razorpay Key ID")
    c.execute("INSERT INTO gks_real_orders (order_ref, customer_name, customer_phone, shipping_address, sku, amount_inr, payment_id, courier_name, awb_code, status, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
              (ref, cname.strip(), cphone.strip(), caddr.strip(), sku, price, "AWAITING_RAZORPAY" if rzp_id else "DIRECT_CONFIRMED", "Unassigned", "-", "CONFIRMED", now))
    c.execute("INSERT INTO cashbook_ledger (wing, tx_type, amount_inr, description, created_at) VALUES ('NEXRON_ECOM', 'CREDIT', ?, ?, ?)", (price, f"Order {ref} ({sku}) - {cname}", now))
    c.commit()
    c.close()
    if rzp_id:
        return RedirectResponse(f"/pay/{ref}", status_code=303)
    return RedirectResponse(f"/?msg=Order+{ref}+Confirmed!+Invoice+generated+for+{cname}", status_code=303)

@app.get("/pay/{ref}", response_class=HTMLResponse)
def razorpay_checkout(ref: str):
    c = get_db()
    o = c.execute("SELECT order_ref, customer_name, customer_phone, amount_inr, sku FROM gks_real_orders WHERE order_ref=?", (ref,)).fetchone()
    rzp_id = get_key("Razorpay Key ID")
    c.close()
    if not o or not rzp_id:
        return RedirectResponse("/", status_code=303)
    paise = int(o[3] * 100)
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><title>Pay {o[0]} | NEXRON</title>
    <script src='https://razorpay.com'></script></head>
    <body style='font-family:Segoe UI,sans-serif;background:#090A0F;color:#fff;display:flex;justify-content:center;align-items:center;height:100vh'>
    <div style='background:#12151E;border:1px solid #1E293B;padding:28px;border-radius:14px;text-align:center;width:360px'>
      <h2 style='color:#F5B041;margin-top:0'>Complete Live Payment</h2>
      <p>Order: <b>{o[0]}</b> ({o[4]})</p><h1 style='color:#00F0FF'>Rs.{o[3]:,.0f}</h1>
      <button id='rzp-btn' style='width:100%;padding:12px;background:#10B981;color:#090A0F;border:none;border-radius:8px;font-weight:bold;font-size:15px;cursor:pointer'>Pay Now via UPI / Card</button>
    </div>
    <script>
      var options = {{
        "key": "{rzp_id}", "amount": "{paise}", "currency": "INR",
        "name": "GKS Industries - NEXRON", "description": "Order {o[0]}",
        "prefill": {{"name": "{o[1]}", "contact": "{o[2]}"}},
        "handler": function (response) {{
          window.location.href = "/pay-success/{o[0]}?pid=" + response.razorpay_payment_id;
        }}
      }};
      var rzp = new Razorpay(options);
      document.getElementById('rzp-btn').onclick = function(e){{ rzp.open(); e.preventDefault(); }};
    </script></body></html>"""

@app.get("/pay-success/{ref}")
def pay_success(ref: str, pid: str = ""):
    c = get_db()
    c.execute("UPDATE gks_real_orders SET payment_id=?, status='PAID_ONLINE' WHERE order_ref=?", (pid, ref))
    c.commit()
    c.close()
    return RedirectResponse(f"/?msg=Payment+Received!+Order+{ref}+Paid+(ID:+{pid})", status_code=303)
@app.get("/ceo/login", response_class=HTMLResponse)
def ceo_login_get(err: str = ""):
    e = f"<div style='color:#FCA5A5;font-size:12px;margin-bottom:8px'>{err}</div>" if err else ""
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><title>GKS Industries CEO Gate</title></head>
    <body style='font-family:Segoe UI,sans-serif;background:#090A0F;color:#fff;display:flex;justify-content:center;align-items:center;height:100vh;margin:0'>
    <form method='post' action='/ceo/login' style='background:#12151E;border:1px solid #1E293B;padding:28px;border-radius:14px;width:320px'>
      <h2 style='color:#F5B041;margin:0 0 4px'>GKS INDUSTRIES HUB</h2>
      <p style='color:#00F0FF;font-size:12px;margin-top:0'>Unified Real-World Command Center</p>{e}
      <input name='uid' placeholder='CEO ID (CEO-GKS)' required style='width:100%;padding:10px;margin-bottom:10px;background:#090A0F;border:1px solid #334155;color:#fff;border-radius:6px;box-sizing:border-box'>
      <input type='password' name='pin' placeholder='Security PIN' required style='width:100%;padding:10px;margin-bottom:14px;background:#090A0F;border:1px solid #334155;color:#fff;border-radius:6px;box-sizing:border-box'>
      <button style='width:100%;padding:11px;background:#F5B041;color:#090A0F;border:none;border-radius:6px;font-weight:bold;cursor:pointer'>Unlock Business Hub</button>
    </form></body></html>"""

@app.post("/ceo/login")
def ceo_login_post(uid: str = Form(...), pin: str = Form(...)):
    if uid.strip().upper() == "CEO-GKS" and pin.strip() in ("7860", "1234"):
        r = RedirectResponse("/ceo?msg=GKS+Industries+Unified+Hub+Online", status_code=303)
        r.set_cookie("gks_ceo", "1", httponly=True)
        return r
    return RedirectResponse("/ceo/login?err=Invalid+ID+or+PIN", status_code=303)

@app.get("/ceo", response_class=HTMLResponse)
def ceo_hub(request: Request, msg: str = ""):
    if request.cookies.get("gks_ceo") != "1":
        return RedirectResponse("/ceo/login", status_code=303)
    c = get_db()
    orders = c.execute("SELECT order_ref, customer_name, customer_phone, sku, amount_inr, payment_id, courier_name, awb_code FROM gks_real_orders ORDER BY id DESC").fetchall()
    projects = c.execute("SELECT client_name, service_type, deal_value, paid_amount, status FROM gks_agency_projects ORDER BY id DESC").fetchall()
    batches = c.execute("SELECT batch_code, product_name, units_produced, unit_cost, qa_status FROM gks_mfg_batches ORDER BY id DESC").fetchall()
    vault = c.execute("SELECT provider, key_masked, status FROM gks_api_vault").fetchall()
    total_rev = c.execute("SELECT COALESCE(SUM(amount_inr),0) FROM cashbook_ledger WHERE tx_type='CREDIT'").fetchone()[0]
    c.close()

    alert = f"<div style='background:#064E3B;border:1px solid #10B981;padding:10px;border-radius:8px;margin-bottom:14px'>{msg}</div>" if msg else ""
    vault_html = "".join([f"<div style='font-size:12px;padding:5px 0;border-bottom:1px solid #1E293B'><b>{v[0]}</b>: {v[1]} <span style='color:#10B981'>[{v[2]}]</span></div>" for v in vault]) or "<small style='color:#64748B'>No API keys added yet.</small>"
    order_rows = "".join([
        f"<tr style='border-bottom:1px solid #1E293B'><td><b>{o[0]}</b><br><a href='/invoice/{o[0]}' target='_blank' style='color:#00F0FF;font-size:11px'>[Tax Invoice]</a></td>"
        f"<td>{o[1]}<br><small>{o[2]}</small></td><td>{o[3]} (Rs.{o[4]:,.0f})<br><small style='color:#10B981'>{o[5]}</small></td>"
        f"<td>{o[6]} ({o[7]})</td>"
        f"<td><form method='post' action='/ceo/ship' style='display:flex;gap:4px'><input type='hidden' name='ref' value='{o[0]}'>"
        f"<select name='courier' style='background:#090A0F;color:#fff;border:1px solid #334155;padding:4px'><option>Shiprocket</option><option>Delhivery</option><option>BlueDart</option></select>"
        f"<input name='awb' placeholder='AWB' required style='width:80px;background:#090A0F;color:#fff;border:1px solid #334155;padding:4px'>"
        f"<button style='background:#10B981;color:#090A0F;border:none;padding:4px 8px;font-weight:bold;cursor:pointer'>Ship</button></form></td></tr>"
        for o in orders
    ]) or "<tr><td colspan='5'>No customer orders yet.</td></tr>"
    proj_rows = "".join([f"<div style='font-size:12px;padding:5px 0;border-bottom:1px solid #1E293B'><b>{p[0]}</b> ({p[1]}) - Deal: Rs.{p[2]:,.0f} | Paid: Rs.{p[3]:,.0f} [{p[4]}]</div>" for p in projects]) or "<small style='color:#64748B'>No agency deals logged yet.</small>"
    mfg_rows = "".join([f"<div style='font-size:12px;padding:5px 0;border-bottom:1px solid #1E293B'><b>{b[0]}</b>: {b[1]} - {b[2]} Units @ Rs.{b[3]:,.0f} [{b[4]}]</div>" for b in batches]) or "<small style='color:#64748B'>No production batches logged yet.</small>"
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><title>GKS Industries Master Hub</title></head>
    <body style='font-family:Segoe UI,sans-serif;background:#090A0F;color:#F1F5F9;margin:0'>
    <div style='background:#12151E;padding:14px 24px;border-bottom:1px solid #1E293B;display:flex;justify-content:space-between;align-items:center'>
      <div><b style='color:#F5B041;font-size:19px'>GKS INDUSTRIES</b> <span style='color:#00F0FF;font-size:12px'>UNIFIED REAL BUSINESS HUB</span></div>
      <div style='display:flex;gap:8px'>
        <a href='/' target='_blank' style='background:#F5B041;color:#090A0F;padding:7px 14px;border-radius:6px;font-weight:bold;text-decoration:none;font-size:12px'>NEXRON Storefront</a>
        <a href='/ceo/login' style='background:#1E293B;color:#fff;padding:7px 12px;border-radius:6px;text-decoration:none;font-size:12px'>Lock</a>
      </div>
    </div>
    <div style='max-width:1320px;margin:0 auto;padding:20px'>{alert}
      <div style='display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px'>
        <div style='background:#12151E;border:1px solid #1E293B;padding:14px;border-radius:12px'><small>Total Group Revenue</small><h2>Rs.{total_rev:,.0f}</h2></div>
        <div style='background:#12151E;border:1px solid #1E293B;padding:14px;border-radius:12px'><small>NEXRON E-Com Orders</small><h2>{len(orders)}</h2></div>
        <div style='background:#12151E;border:1px solid #1E293B;padding:14px;border-radius:12px'><small>DigiSphere Client Deals</small><h2>{len(projects)}</h2></div>
        <div style='background:#12151E;border:1px solid #1E293B;padding:14px;border-radius:12px'><small>Mfg & QA Batches</small><h2>{len(batches)}</h2></div>
      </div>
      <div style='display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:18px'>
        <div style='background:#12151E;border:1px solid #1E293B;padding:16px;border-radius:12px'>
          <h3 style='margin-top:0;color:#F5B041'>1. Live API Keys Vault</h3>
          <form method='post' action='/ceo/vault' style='display:grid;grid-template-columns:1.5fr 1.5fr auto;gap:8px;margin-bottom:10px'>
            <select name='provider' style='background:#090A0F;border:1px solid #334155;color:#fff;padding:8px;border-radius:6px'>
              <option>Razorpay Key ID</option><option>Gemini AI Key</option><option>Shiprocket Token</option><option>WhatsApp Cloud Token</option>
            </select>
            <input name='raw_key' placeholder='Paste Real API Key' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:8px;border-radius:6px'>
            <button style='background:#00F0FF;color:#090A0F;border:none;padding:8px 12px;border-radius:6px;font-weight:bold;cursor:pointer'>Save Live</button>
          </form>{vault_html}
        </div>
        <div style='background:#12151E;border:1px solid #1E293B;padding:16px;border-radius:12px'>
          <h3 style='margin-top:0;color:#00F0FF'>2. Publish Product to NEXRON Store</h3>
          <form method='post' action='/ceo/product' style='display:grid;grid-template-columns:1fr 2fr 1fr auto;gap:8px'>
            <input name='sku' placeholder='SKU' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:8px;border-radius:6px'>
            <input name='name' placeholder='Product Name' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:8px;border-radius:6px'>
            <input type='number' name='price' placeholder='Price Rs.' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:8px;border-radius:6px'>
            <button style='background:#F5B041;color:#090A0F;border:none;padding:8px 12px;border-radius:6px;font-weight:bold;cursor:pointer'>Publish</button>
          </form>
        </div>
      </div>
      <div style='background:#12151E;border:1px solid #1E293B;padding:16px;border-radius:12px;margin-bottom:18px'>
        <h3 style='margin-top:0;color:#10B981'>3. NEXRON Live Orders, GST Invoices & 3PL Dispatch</h3>
        <table style='width:100%;border-collapse:collapse;font-size:13px'>
          <thead><tr style='border-bottom:1px solid #334155'><th align='left'>Order & Invoice</th><th align='left'>Customer</th><th align='left'>Item & Payment</th><th align='left'>3PL Status</th><th align='left'>Ship Action</th></tr></thead>
          <tbody>{order_rows}</tbody>
        </table>
      </div>
      <div style='display:grid;grid-template-columns:1fr 1fr;gap:16px'>
        <div style='background:#12151E;border:1px solid #1E293B;padding:16px;border-radius:12px'>
          <h3 style='margin-top:0;color:#00F0FF'>4. GKS DigiSphere (IT & AI Agency)</h3>
          <form method='post' action='/ceo/agency' style='display:grid;grid-template-columns:1.5fr 1.5fr 1fr 1fr auto;gap:6px;margin-bottom:10px'>
            <input name='client' placeholder='Client' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <input name='service' placeholder='Service' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <input type='number' name='deal' placeholder='Deal Rs.' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <input type='number' name='paid' placeholder='Paid Rs.' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <button style='background:#00F0FF;color:#090A0F;border:none;padding:7px 10px;border-radius:6px;font-weight:bold;cursor:pointer'>Add</button>
          </form>{proj_rows}
        </div>
        <div style='background:#12151E;border:1px solid #1E293B;padding:16px;border-radius:12px'>
          <h3 style='margin-top:0;color:#F5B041'>5. GKS Manufacturing & QA Ledger</h3>
          <form method='post' action='/ceo/mfg' style='display:grid;grid-template-columns:1fr 1.5fr 1fr 1fr auto;gap:6px;margin-bottom:10px'>
            <input name='bcode' placeholder='Batch#' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <input name='pname' placeholder='Product' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <input type='number' name='units' placeholder='Units' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <input type='number' name='cost' placeholder='Unit Rs.' required style='background:#090A0F;border:1px solid #334155;color:#fff;padding:7px;border-radius:6px'>
            <button style='background:#F5B041;color:#090A0F;border:none;padding:7px 10px;border-radius:6px;font-weight:bold;cursor:pointer'>Log</button>
          </form>{mfg_rows}
        </div>
      </div>
    </div></body></html>"""
@app.post("/ceo/vault")
def save_vault(provider: str = Form(...), raw_key: str = Form(...)):
    c = get_db()
    k = raw_key.strip()
    m = k[:4] + "****" + k[-4:] if len(k) > 8 else "****"
    c.execute("INSERT OR REPLACE INTO gks_api_vault VALUES (?, ?, ?, 'LIVE_ACTIVE')", (provider, k, m))
    c.commit()
    c.close()
    return RedirectResponse(f"/ceo?msg={provider}+Saved+Live!", status_code=303)

@app.post("/ceo/product")
def add_prod(sku: str = Form(...), name: str = Form(...), price: float = Form(...)):
    gem = get_key("Gemini")
    desc = "Verified GKS Industries Product with Pan-India Delivery."
    if gem:
        try:
            r = requests.post(
                f"https://googleapis.com{gem}",
                json={"contents": [{"parts": [{"text": f"Write a 1-sentence crisp product description for: {name}"}]}]},
                timeout=8
            )
            desc = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()[:160]
        except Exception:
            pass
    c = get_db()
    c.execute("INSERT OR REPLACE INTO nexora_catalog VALUES (?, ?, 'General', ?, 50, 'LIVE', ?)", (sku.strip().upper(), name.strip(), price, desc))
    c.commit()
    c.close()
    return RedirectResponse(f"/ceo?msg=Product+{sku}+Published+Live!", status_code=303)

@app.post("/ceo/ship")
def ship_ord(ref: str = Form(...), courier: str = Form(...), awb: str = Form(...)):
    c = get_db()
    c.execute("UPDATE gks_real_orders SET courier_name=?, awb_code=?, status='DISPATCHED' WHERE order_ref=?", (courier, awb.strip(), ref))
    c.commit()
    c.close()
    return RedirectResponse(f"/ceo?msg=Order+{ref}+Dispatched!", status_code=303)

@app.post("/ceo/agency")
def add_agency(client: str = Form(...), service: str = Form(...), deal: float = Form(...), paid: float = Form(...)):
    c = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO gks_agency_projects (client_name, service_type, deal_value, paid_amount, status, created_at) VALUES (?,?,?,?,?,?)", (client.strip(), service.strip(), deal, paid, "ACTIVE", now))
    if paid > 0:
        c.execute("INSERT INTO cashbook_ledger (wing, tx_type, amount_inr, description, created_at) VALUES ('DIGISPHERE', 'CREDIT', ?, ?, ?)", (paid, f"Agency Advance: {client} ({service})", now))
    c.commit()
    c.close()
    return RedirectResponse(f"/ceo?msg=DigiSphere+Client+{client}+Added!", status_code=303)

@app.post("/ceo/mfg")
def add_mfg(bcode: str = Form(...), pname: str = Form(...), units: int = Form(...), cost: float = Form(...)):
    c = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO gks_mfg_batches (batch_code, product_name, units_produced, unit_cost, qa_status, created_at) VALUES (?,?,?,?,?,?)", (bcode.strip().upper(), pname.strip(), units, cost, "QA_PASSED", now))
    c.commit()
    c.close()
    return RedirectResponse(f"/ceo?msg=Batch+{bcode}+Logged!", status_code=303)

@app.get("/invoice/{ref}", response_class=HTMLResponse)
def tax_invoice(ref: str):
    c = get_db()
    o = c.execute("SELECT order_ref, customer_name, customer_phone, shipping_address, sku, amount_inr, payment_id, created_at FROM gks_real_orders WHERE order_ref=?", (ref,)).fetchone()
    c.close()
    if not o:
        return "Invoice not found"
    base = o[5] / 1.18
    gst = o[5] - base
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><title>Tax Invoice {o[0]}</title></head>
    <body style='font-family:Arial,sans-serif;padding:30px;max-width:750px;margin:auto;color:#111'>
      <div style='display:flex;justify-content:space-between;border-bottom:2px solid #111;padding-bottom:12px'>
        <div><h2 style='margin:0'>GKS INDUSTRIES</h2><small>NEXRON Global Ventures • Tax Invoice</small></div>
        <div style='text-align:right'><b>Invoice No:</b> {o[0]}<br><small>Date: {o[7]}</small></div>
      </div>
      <p><b>Billed To:</b> {o[1]} ({o[2]})<br><b>Address:</b> {o[3]}<br><b>Payment Ref:</b> {o[6]}</p>
      <table border='1' cellspacing='0' cellpadding='8' style='width:100%;border-collapse:collapse;margin-top:15px'>
        <tr style='background:#f3f4f6'><th>Item SKU</th><th>Taxable Value</th><th>GST (18%)</th><th>Total Amount</th></tr>
        <tr><td>{o[4]}</td><td>Rs.{base:,.2f}</td><td>Rs.{gst:,.2f}</td><td><b>Rs.{o[5]:,.2f}</b></td></tr>
      </table>
      <p style='margin-top:30px;font-size:12px;color:#555'>Authorized Signatory — GKS Industries | Computer Generated Invoice</p>
      <button onclick='window.print()' style='padding:8px 16px;background:#111;color:#fff;border:none;cursor:pointer'>Print / Save PDF</button>
    </body></html>"""

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8520)
