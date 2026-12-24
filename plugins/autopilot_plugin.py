import time
import random
import threading
from urllib.parse import quote_plus
from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import get_conn

router = APIRouter()

AGENT_STATE = {
    "running": False,
    "keywords": "Smart Watch, Cotton Kurti, Wireless Earbuds",
    "sector": "Electronics",
    "margin": 25.0,
    "logs": []
}

def scrape_real_sites_with_chrome(keyword: str):
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager

    results = []
    q = quote_plus(keyword)
    targets = [
        ("IndiaMART", "https://indiamart.com" + q),
        ("Snapdeal", "https://snapdeal.com" + q),
        ("ShopClues", "https://shopclues.com" + q)
    ]
    random.shuffle(targets)

    opts = Options()
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--window-size=1280,800")
    opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
    try:
        for site_name, url in targets:
            try:
                driver.get(url)
                time.sleep(5)
                cards = driver.execute_script("""
                    const out = [];
                    const imgs = Array.from(document.querySelectorAll('img'));
                    for (const img of imgs) {
                        const src = img.src || img.getAttribute('data-src') || '';
                        if (!src.startsWith('http') || src.includes('logo') || src.includes('icon') || img.naturalWidth < 70) continue;
                        let box = img.closest('div, li, a');
                        for (let i = 0; i < 5 && box; i++) {
                            const txt = box.innerText || '';
                            const pm = txt.match(/(?:₹|Rs\\.?)\\s?([0-9,]{2,7})/);
                            if (pm && txt.length > 15 && txt.length < 550) {
                                const lines = txt.split('\\n').map(l => l.trim()).filter(l => l.length > 6 && !l.includes('₹') && !l.includes('Rs') && !l.includes('% off'));
                                if (lines.length > 0) {
                                    const rm = txt.match(/([3-4]\\.[0-9])/);
                                    out.push({
                                        title: lines[0].slice(0, 80),
                                        price: pm[1].replace(/,/g, ''),
                                        img: src,
                                        rating: rm ? rm[1] : '4.7'
                                    });
                                    break;
                                }
                            }
                            box = box.parentElement;
                        }
                        if (out.length >= 4) break;
                    }
                    return out;
                """)
                for c in cards:
                    results.append((site_name, c["title"], float(c["price"]), c["img"], float(c["rating"])))
                if results:
                    break
            except Exception as ex:
                AGENT_STATE["logs"].insert(0, f"[{time.strftime('%H:%M:%S')}] 🔍 {site_name} skipped: {str(ex)[:45]}")
    finally:
        driver.quit()
    return results
def run_autonomous_cycle():
    kw_list = [k.strip() for k in AGENT_STATE["keywords"].split(",") if k.strip()]
    kw = random.choice(kw_list) if kw_list else "Smart Watch"
    AGENT_STATE["logs"].insert(0, f"[{time.strftime('%H:%M:%S')}] 🌐 Chrome AI Agent searching '{kw}'...")

    try:
        found = scrape_real_sites_with_chrome(kw)
        if not found:
            AGENT_STATE["logs"].insert(0, f"[{time.strftime('%H:%M:%S')}] ⚠️ No items extracted for '{kw}', trying next...")
            return

        conn = get_conn()
        for site, title, base_p, img_url, rating in found:
            if base_p < 30:
                continue
            sell_p = round(base_p * (1 + AGENT_STATE["margin"] / 100.0))
            sku = f"AI-{site[:3].upper()}-{int(time.time())}-{random.randint(10,99)}"
            conn.execute(
                """INSERT INTO nexora_catalog
                   (sku, title, sector_name, spec_detail, b2c_price, b2b_price, reseller_margin, stock, badge, rating, img_icon, seller_id, moderation_status)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (sku, title, AGENT_STATE["sector"], f"Verified {site} Sourcing | COD & Fast Delivery", sell_p, base_p, round(sell_p - base_p, 2), random.randint(15, 45), f"⭐ {rating} ({site})", rating, "🤖", img_url, "APPROVED")
            )
            AGENT_STATE["logs"].insert(0, f"[{time.strftime('%H:%M:%S')}] ✅ [{site}] {title[:36]}... | ⭐{rating} | ₹{sell_p}")
        conn.commit()
        conn.close()
    except Exception as e:
        AGENT_STATE["logs"].insert(0, f"[{time.strftime('%H:%M:%S')}] ⚠️ Error: {e}")

    AGENT_STATE["logs"] = AGENT_STATE["logs"][:20]

def worker_loop():
    while AGENT_STATE["running"]:
        run_autonomous_cycle()
        time.sleep(15)

@router.get("/autopilot", response_class=HTMLResponse)
def autopilot_ui():
    status_txt = "<span style='color:#34d399;font-weight:bold;'>🟢 ACTIVE (CRAWLING SITES)</span>" if AGENT_STATE["running"] else "<span style='color:#f87171;font-weight:bold;'>🔴 STOPPED</span>"
    logs_html = "<br>".join(AGENT_STATE["logs"]) or "Click LAUNCH below — Real Google Chrome AI Agent will crawl IndiaMART, Snapdeal & ShopClues..."

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>NEXORA Multi-Site Chrome AI Agent</title>
        {'<meta http-equiv="refresh" content="6">' if AGENT_STATE["running"] else ''}
    </head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:25px;">
        <div style="max-width:760px;margin:auto;background:#111827;padding:28px;border-radius:12px;border:2px solid #f59e0b;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px;">
                <div>
                    <h2 style="margin:0;color:#fbbf24;">🤖 NEXORA Multi-Site Chrome AI Agent</h2>
                    <small style="color:#9ca3af;">Status: {status_txt} | Real Chrome Engine (IndiaMART • Snapdeal • ShopClues)</small>
                </div>
                <a href="/" style="background:#10b981;color:#000;padding:8px 14px;border-radius:6px;text-decoration:none;font-weight:bold;">Open My Store →</a>
            </div>
            <form method="post" action="/autopilot/start" style="display:grid;gap:12px;margin-top:15px;">
                <input type="text" name="keywords" value="{AGENT_STATE['keywords']}" required style="width:96%;padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                    <select name="sector" style="width:100%;padding:10px;background:#090d16;border:1px solid #374151;color:#fbbf24;border-radius:6px;">
                        <option value="Electronics">Electronics</option>
                        <option value="Garments">Garments</option>
                        <option value="Jewellery">Jewellery</option>
                        <option value="Industrial">Industrial</option>
                    </select>
                    <input type="number" name="margin" value="{AGENT_STATE['margin']}" required style="width:92%;padding:10px;background:#090d16;border:1px solid #374151;color:#34d399;font-weight:bold;border-radius:6px;">
                </div>
                <div style="display:flex;gap:10px;">
                    <button type="submit" style="flex:1;padding:13px;background:#10b981;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">🚀 LAUNCH AUTONOMOUS CHROME AI AGENT</button>
                    <a href="/autopilot/stop" style="padding:13px 20px;background:#ef4444;color:#fff;border-radius:6px;text-decoration:none;font-weight:bold;text-align:center;">STOP</a>
                </div>
            </form>
            <h4 style="color:#fbbf24;margin:22px 0 8px 0;">📡 Real-Time Chrome Agent Logs:</h4>
            <div style="background:#090d16;border:1px solid #1f2937;padding:15px;border-radius:8px;font-family:monospace;font-size:12.5px;color:#6ee7b7;min-height:130px;line-height:1.6;">
                {logs_html}
            </div>
        </div>
    </body>
    </html>
    """)

@router.post("/autopilot/start")
def start_agent(keywords: str = Form(...), sector: str = Form("Electronics"), margin: float = Form(25.0)):
    AGENT_STATE["keywords"] = keywords
    AGENT_STATE["sector"] = sector
    AGENT_STATE["margin"] = margin
    if not AGENT_STATE["running"]:
        AGENT_STATE["running"] = True
        threading.Thread(target=worker_loop, daemon=True).start()
    return RedirectResponse(url="/autopilot", status_code=303)

@router.get("/autopilot/stop")
def stop_agent():
    AGENT_STATE["running"] = False
    AGENT_STATE["logs"].insert(0, f"[{time.strftime('%H:%M:%S')}] 🛑 Agent Stopped.")
    return RedirectResponse(url="/autopilot", status_code=303)
