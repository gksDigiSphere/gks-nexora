import os
import sqlite3
import time
import shutil
from fastapi import FastAPI, Request, Form, File, UploadFile, WebSocket
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from labs_bridge_api import router as labs_router
import nexora_backend as nb

from nexora_modules import (
    factory_routes,
    library_routes,
    admin_routes,
    payment_license_vault,
    ai_pricing_estimator,
    sandbox_preview_engine,
    vendor_partner_hub
)
from mission_sync import sync_project_mission

nb.init_v3_enterprise_db()

app = FastAPI(title="NEXORA 3D v3.0 | Ganguli AI Labs Ecosystem", version="3.0.0")
app = FastAPI(title="NEXORA 3D v3.0 | Ganguli AI Labs Ecosystem", version="3.0.0")
app.include_router(labs_router)

os.makedirs("uploads", exist_ok=True)
os.makedirs("storage/uploads", exist_ok=True)
if os.path.isdir("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# Register All v3.0 Modular Routers
app.include_router(factory_routes.router, tags=["12-Stage AI Factory"])
app.include_router(library_routes.router, prefix="/api/library", tags=["My Library API"])
app.include_router(payment_license_vault.router, prefix="/billing", tags=["Payments & License Vault"])
app.include_router(ai_pricing_estimator.router, prefix="/ai-quote", tags=["AI Pricing Estimator"])
app.include_router(sandbox_preview_engine.router, prefix="/sandbox", tags=["Live Sandbox Preview"])
app.include_router(vendor_partner_hub.router, prefix="/creators", tags=["Multi-Vendor Creator Hub"])
app.include_router(admin_routes.router, prefix="/ceo-command", tags=["CEO Command API"])

@app.on_event("startup")
async def startup_event():
    sync_project_mission()

@app.websocket("/ws/build-status/{ticket_id}")
async def build_status_ws(websocket: WebSocket, ticket_id: str):
    await websocket.accept()
    conn = nb.get_conn()
    job = conn.execute("SELECT * FROM nexora_factory_jobs WHERE build_ref=? OR ticket_id=?", (ticket_id, ticket_id)).fetchone()
    conn.close()
    if job:
        await websocket.send_json(dict(job))
    else:
        await websocket.send_json({"ticket": ticket_id, "stage": "12/12", "status": "DELIVERED"})
import os
import sqlite3
import time
import shutil
from fastapi import FastAPI, Request, Form, File, UploadFile, WebSocket
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import nexora_backend as nb

from nexora_modules import (
    factory_routes,
    library_routes,
    admin_routes,
    payment_license_vault,
    ai_pricing_estimator,
    sandbox_preview_engine,
    vendor_partner_hub
)
from mission_sync import sync_project_mission

nb.init_v3_enterprise_db()

app = FastAPI(title="NEXORA 3D v3.0 | Ganguli AI Labs Ecosystem", version="3.0.0")

os.makedirs("uploads", exist_ok=True)
os.makedirs("storage/uploads", exist_ok=True)
if os.path.isdir("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# Register All v3.0 Modular Routers
app.include_router(factory_routes.router, tags=["12-Stage AI Factory"])
app.include_router(library_routes.router, prefix="/api/library", tags=["My Library API"])
app.include_router(payment_license_vault.router, prefix="/billing", tags=["Payments & License Vault"])
app.include_router(ai_pricing_estimator.router, prefix="/ai-quote", tags=["AI Pricing Estimator"])
app.include_router(sandbox_preview_engine.router, prefix="/sandbox", tags=["Live Sandbox Preview"])
app.include_router(vendor_partner_hub.router, prefix="/creators", tags=["Multi-Vendor Creator Hub"])
app.include_router(admin_routes.router, prefix="/ceo-command", tags=["CEO Command API"])

@app.on_event("startup")
async def startup_event():
    sync_project_mission()

@app.websocket("/ws/build-status/{ticket_id}")
async def build_status_ws(websocket: WebSocket, ticket_id: str):
    await websocket.accept()
    conn = nb.get_conn()
    job = conn.execute("SELECT * FROM nexora_factory_jobs WHERE build_ref=? OR ticket_id=?", (ticket_id, ticket_id)).fetchone()
    conn.close()
    if job:
        await websocket.send_json(dict(job))
    else:
        await websocket.send_json({"ticket": ticket_id, "stage": "12/12", "status": "DELIVERED"})
def get_db():
    conn = nb.get_conn()
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE IF NOT EXISTS seller_uploads (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, category TEXT, price TEXT, image_url TEXT, pdf_url TEXT, item_type TEXT DEFAULT 'digital', created_at REAL)")
    conn.execute("CREATE TABLE IF NOT EXISTS library_items (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, item_id INTEGER, title TEXT, category TEXT, pdf_url TEXT, created_at REAL)")
    conn.execute("CREATE TABLE IF NOT EXISTS custom_orders (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, service TEXT, title TEXT, details TEXT, status TEXT, created_at REAL)")
    conn.commit()
    return conn

def is_service_item(item: dict) -> bool:
    text = f"{item.get('category','')} {item.get('name','')} {item.get('item_type','')}".lower()
    if item.get("pdf_url"):
        return False
    service_keywords = ["form", "app", "web", "client", "service", "custom", "development", "software", "automation"]
    return any(k in text for k in service_keywords)

def base_layout(title: str, content: str):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} | NEXORA 3D v3.0</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin:0; background:radial-gradient(circle at 20% 10%, #162040 0%, #060a17 60%, #020308 100%); color:#f8fafc; font-family:sans-serif; }}
    .lux-nav {{ display:flex; align-items:center; justify-content:space-between; padding:16px 32px; background:rgba(6,10,22,0.88); border-bottom:1px solid rgba(56,189,248,0.2); position:sticky; top:0; z-index:100; }}
    .lux-links a {{ color:#cbd5e1; text-decoration:none; margin-left:14px; font-weight:600; font-size:14px; padding:8px 12px; border-radius:10px; }}
    .lux-links a:hover {{ color:#fff; background:rgba(56,189,248,0.14); }}
    .lux-wrap {{ max-width:1100px; margin:36px auto; padding:0 24px; }}
    .lux-card {{ background:rgba(15,23,42,0.72); border:1px solid rgba(255,255,255,0.1); border-radius:22px; padding:32px; }}
    .lux-input, .lux-select, .lux-area {{ width:100%; padding:13px 16px; margin-top:8px; margin-bottom:18px; border-radius:12px; border:1px solid rgba(56,189,248,0.28); background:rgba(7,12,26,0.9); color:#f8fafc; font-size:14px; }}
    .lux-btn {{ display:inline-block; text-decoration:none; background:linear-gradient(135deg,#38bdf8,#6366f1); color:#020617; font-weight:800; border:none; padding:13px 26px; border-radius:12px; cursor:pointer; font-size:14px; }}
    .lux-badge {{ display:inline-block; padding:5px 12px; border-radius:999px; background:rgba(56,189,248,0.14); border:1px solid rgba(56,189,248,0.35); color:#38bdf8; font-size:11px; font-weight:700; margin-bottom:12px; }}
  </style>
</head>
<body>
  <div class="lux-nav">
    <div><strong style="font-size:20px;letter-spacing:2px;color:#fff;">NEXORA 3D</strong> <span style="font-size:12px;color:#38bdf8;margin-left:10px;">v3.0 • Ganguli AI Labs</span></div>
    <div class="lux-links">
      <a href="/">Storefront</a>
      <a href="/factory" style="color:#38bdf8;">AI Factory</a>
      <a href="/custom-order">Custom Build</a>
      <a href="/my-library">My Library</a>
      <a href="/seller">Seller Centre</a>
      <a href="/ceo">CEO Command</a>
    </div>
  </div>
  <div class="lux-wrap">{content}</div>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def home(request: Request, q: str = "", cat: str = ""):
    conn = get_db()
    rows = conn.execute("SELECT * FROM seller_uploads ORDER BY id DESC").fetchall()
    v3_rows = conn.execute("SELECT * FROM nexora_products WHERE moderation_status='APPROVED' ORDER BY id DESC").fetchall()
    conn.close()

    items = []
    for r in rows:
        d = dict(r)
        d["is_service"] = is_service_item(d)
        items.append(d)

    for p in v3_rows:
        pd = dict(p)
        items.append({
            "id": pd["id"] + 1000,
            "name": pd["title"],
            "category": pd["category"],
            "price": pd["price_inr"],
            "pdf_url": pd["file_path"],
            "image_url": "",
            "is_service": pd["product_type"] in ("Web App/SaaS", "AI Tool", "Digital Service")
        })

    if q:
        items = [i for i in items if q.lower() in str(i).lower()]
    if cat and cat.lower() != "all":
        items = [i for i in items if cat.lower() in str(i).lower()]

    if os.path.exists("templates/storefront.html"):
        return templates.TemplateResponse("storefront.html", {"request": request, "items": items, "q": q, "cat": cat})
    return HTMLResponse(base_layout("Storefront", "<div class='lux-card'><h1>NEXORA 3D v3.0 Storefront</h1></div>"))

@app.get("/acquire/{item_id}", response_class=HTMLResponse)
def acquire_page(item_id: int, unlocked: int = 0, email: str = ""):
    conn = get_db()
    if item_id > 1000:
        row = conn.execute("SELECT id, title as name, category, file_path as pdf_url, product_type FROM nexora_products WHERE id=?", (item_id - 1000,)).fetchone()
    else:
        row = conn.execute("SELECT * FROM seller_uploads WHERE id=?", (item_id,)).fetchone()
    conn.close()

    if not row:
        return HTMLResponse(base_layout("Not Found", "<div class='lux-card'><h2>Asset Not Found</h2></div>"))
    item = dict(row)
    if is_service_item(item):
        return RedirectResponse(url=f"/custom-order?service={item['name']}", status_code=303)
    if unlocked and email:
        dl_btn = f"<a class='lux-btn' style='background:linear-gradient(135deg,#10b981,#059669);color:#fff;' href='{item['pdf_url']}' download>Download PDF / eBook Now</a>" if item.get("pdf_url") else "<p style='color:#34d399;'>Digital Asset Unlocked in your My Library!</p>"
        body = f"<div class='lux-card'><span class='lux-badge'>SAVED TO MY LIBRARY • FREE</span><h1>{item['name']}</h1><p style='color:#94a3b8;'>Added to <strong>{email}</strong>'s library vault.</p><div style='margin-top:24px;display:flex;gap:14px;'>{dl_btn}<a class='lux-btn' href='/my-library?email={email}'>Open My Library</a></div></div>"
        return HTMLResponse(base_layout(item["name"], body))
    body = f"<div class='lux-card' style='max-width:600px;margin:auto;'><span class='lux-badge'>INSTANT DIGITAL DOWNLOAD • FREE</span><h1>{item['name']}</h1><p style='color:#94a3b8;'>Enter your email to unlock download and save to <strong>My Library</strong>.</p><form method='post' action='/acquire/{item_id}'><label>Email Address *</label><input class='lux-input' type='email' name='email' placeholder='reader@gmail.com' required><button class='lux-btn' type='submit'>Unlock Download &amp; Save</button></form></div>"
    return HTMLResponse(base_layout(item["name"], body))

@app.post("/acquire/{item_id}")
def process_acquire(item_id: int, email: str = Form(...)):
    clean_email = email.strip().lower()
    conn = get_db()
    if item_id > 1000:
        row = conn.execute("SELECT id, title as name, category, file_path as pdf_url FROM nexora_products WHERE id=?", (item_id - 1000,)).fetchone()
    else:
        row = conn.execute("SELECT * FROM seller_uploads WHERE id=?", (item_id,)).fetchone()

    if row:
        item = dict(row)
        if not conn.execute("SELECT id FROM library_items WHERE email=? AND item_id=?", (clean_email, item_id)).fetchone():
            conn.execute("INSERT INTO library_items (email, item_id, title, category, pdf_url, created_at) VALUES (?, ?, ?, ?, ?, ?)", (clean_email, item_id, item["name"], item["category"], item.get("pdf_url", ""), time.time()))
            conn.commit()
    conn.close()
    return RedirectResponse(url=f"/acquire/{item_id}?unlocked=1&email={clean_email}", status_code=303)
@app.get("/custom-order", response_class=HTMLResponse)
def custom_order_page(submitted: int = 0, service: str = ""):
    alert = "<div style='padding:14px;border-radius:12px;background:rgba(16,185,129,0.18);border:1px solid #10b981;color:#6ee7b7;margin-bottom:20px;'>Request submitted & queued into 12-Stage AI Factory!</div>" if submitted else ""
    first_opt = f"<option>{service}</option>" if service else ""
    body = f"""
    <div class="lux-card">
      <span class="lux-badge">GANGULI AI LABS 12-STAGE MANUFACTURING</span>
      <h1 style="margin:0 0 8px 0;">Custom Build &amp; Digital Service Desk</h1>
      <p style="color:#94a3b8;margin-bottom:24px;">Submit your specifications below. Our 12-Stage Autonomous AI Factory will build and deliver your asset directly to My Library.</p>
      {alert}
      <form method="post" action="/custom-order">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">
          <div><label>Full Name *</label><input class="lux-input" name="name" placeholder="e.g., Rahul Kumar" required></div>
          <div><label>Email Address *</label><input class="lux-input" type="email" name="email" placeholder="e.g., rahul@gmail.com" required></div>
        </div>
        <label>Select Service *</label>
        <select class="lux-select" name="service">
          {first_opt}
          <option>AI Web &amp; Mobile App Development</option>
          <option>Custom Automation &amp; Enterprise Software</option>
          <option>Digital Form &amp; Documentation Suite</option>
          <option>3D Brand Identity &amp; UI/UX System</option>
        </select>
        <label>Project Title *</label>
        <input class="lux-input" name="title" placeholder="e.g., Enterprise GST Billing &amp; Inventory System" required>
        <label>Project Details &amp; Requirements *</label>
        <textarea class="lux-area" name="details" rows="4" placeholder="Describe your features..." required></textarea>
        <button class="lux-btn" type="submit">Dispatch to 12-Stage AI Factory</button>
      </form>
    </div>"""
    return HTMLResponse(base_layout("Custom Build & Services", body))

@app.get("/my-library", response_class=HTMLResponse)
def my_library(email: str = ""):
    lib_html = "<p style='color:#94a3b8;'>No eBooks or digital downloads found for this email yet.</p>"
    orders_html = "<p style='color:#94a3b8;'>No custom AI factory builds found for this email.</p>"
    wallet_badge = ""

    if email:
        clean_email = email.strip().lower()
        conn = get_db()
        lib_rows = conn.execute("SELECT * FROM library_items WHERE email=? ORDER BY id DESC", (clean_email,)).fetchall()
        factory_rows = []
        try:
            factory_rows = conn.execute("SELECT * FROM nexora_factory_jobs WHERE customer_email=? OR client_email=? ORDER BY id DESC", (clean_email, clean_email)).fetchall()
        except Exception:
            pass
        wallet_row = conn.execute("SELECT * FROM nexora_wallets WHERE user_email=?", (clean_email,)).fetchone()
        conn.close()

        if wallet_row:
            wallet_badge = f"<div style='padding:12px 16px;background:rgba(56,189,248,0.12);border:1px solid #38bdf8;border-radius:12px;margin-bottom:20px;color:#38bdf8;font-weight:700;'>Nexora Credit Wallet Balance: Rs.{wallet_row['credit_balance']} | Referral Code: {wallet_row['referral_code']}</div>"

        if lib_rows:
            cards = []
            for r in lib_rows:
                btn = f"<a class='lux-btn' style='padding:9px 18px;font-size:12px;background:linear-gradient(135deg,#10b981,#059669);color:#fff;' href='{r['pdf_url']}' download>Download PDF</a>" if r["pdf_url"] else "<span style='color:#34d399;font-size:12px;'>Unlocked</span>"
                cards.append(f"<div style='padding:14px;border:1px solid rgba(52,211,153,0.3);border-radius:12px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;'><div><strong>{r['title']}</strong><div style='font-size:12px;color:#94a3b8;'>{r['category']}</div></div>{btn}</div>")
            lib_html = "".join(cards)

        if factory_rows:
            f_cards = []
            for r in factory_rows:
                rd = dict(r)
                bref = rd.get("build_ref") or rd.get("ticket_id", "NXF-JOB")
                title = rd.get("project_title") or rd.get("app_name", "Custom AI App")
                stage = rd.get("current_stage", "In Production")
                sandbox_btn = f"<a class='lux-btn' style='padding:8px 14px;font-size:12px;' href='/sandbox/live/{bref}' target='_blank'>Live Sandbox</a>"
                f_cards.append(f"<div style='padding:14px;border:1px solid rgba(56,189,248,0.25);border-radius:12px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;'><div><strong>{title}</strong> <span style='color:#38bdf8;'>[{bref}]</span><div style='font-size:12px;color:#94a3b8;'>Stage: {stage}</div></div>{sandbox_btn}</div>")
            orders_html = "".join(f_cards)

    body = f"""
    <div class="lux-card">
      <h1 style="margin-top:0;">My Digital Library &amp; AI Factory Vault</h1>
      <form method="get" action="/my-library" style="display:flex;gap:12px;max-width:520px;margin-bottom:28px;">
        <input class="lux-input" style="margin:0;" type="email" name="email" value="{email}" placeholder="Enter your email..." required>
        <button class="lux-btn" type="submit">Open Library</button>
      </form>
      {wallet_badge}
      <h3 style="color:#34d399;">Downloaded eBooks, PDFs &amp; Digital Vault</h3>
      {lib_html}
      <h3 style="color:#38bdf8;margin-top:28px;">12-Stage Autonomous AI Factory Builds</h3>
      {orders_html}
    </div>"""
    return HTMLResponse(base_layout("My Library", body))

@app.get("/seller", response_class=HTMLResponse)
def seller(request: Request):
    if os.path.exists("templates/seller.html"):
        return templates.TemplateResponse("seller.html", {"request": request})
    return HTMLResponse(base_layout("Seller Centre", "<div class='lux-card'><h1>Seller Centre</h1></div>"))

@app.post("/seller/add")
async def seller_add_item(
    name: str = Form(...),
    category: str = Form("Digital Templates & PDFs"),
    price: str = Form("0"),
    image_url: str = Form(""),
    pdf_file: UploadFile = File(None)
):
    saved_pdf = ""
    if pdf_file and pdf_file.filename:
        safe_name = f"{int(time.time())}_{pdf_file.filename.replace(' ', '_')}"
        file_path = os.path.join("uploads", safe_name)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(pdf_file.file, buffer)
        saved_pdf = f"/download-pdf/{safe_name}"

    conn = get_db()
    conn.execute(
        "INSERT INTO seller_uploads (name, category, price, image_url, pdf_url, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (name, category, price, image_url, saved_pdf, time.time())
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/", status_code=303)

@app.get("/download-pdf/{filename}")
async def download_pdf(filename: str):
    file_path = os.path.join("uploads", filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=filename)
    return {"detail": "File not found"}

@app.get("/ceo", response_class=HTMLResponse)
def ceo(request: Request):
    if os.path.exists("templates/control.html"):
        return templates.TemplateResponse("control.html", {"request": request})
    return HTMLResponse(base_layout("CEO Command", "<div class='lux-card'><h1>CEO Command</h1></div>"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("nexora_app:app", host="127.0.0.1", port=8000, reload=True)
