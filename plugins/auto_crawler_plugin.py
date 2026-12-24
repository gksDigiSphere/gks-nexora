import re
import time
import urllib.request
from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import get_conn

router = APIRouter()

def fetch_live_product_from_url(url: str):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    )
    html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")

    title_m = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
    if not title_m:
        title_m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip()[:90] if title_m else "AI Sourced Product"

    img_m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
    img = img_m.group(1).strip() if img_m else "https://unsplash.com"

    price_m = re.search(r"(?:₹|Rs\.?|INR)\s*([0-9,]+)", html)
    base_price = float(price_m.group(1).replace(",", "")) if price_m else 799.0

    return title, img, base_price

@router.get("/auto-crawler", response_class=HTMLResponse)
def ai_crawler_dashboard(msg: str = ""):
    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>NEXORA Autonomous AI Sourcing Agent</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:25px;">
        <div style="max-width:650px;margin:auto;background:#111827;padding:28px;border-radius:12px;border:2px solid #10b981;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px;">
                <div>
                    <h2 style="margin:0;color:#34d399;">🤖 NEXORA AI Web-Crawler & Auto-Sourcing Agent</h2>
                    <small style="color:#9ca3af;">Paste any Supplier/Product URL — AI extracts Photo, Title, Price & adds your Margin automatically</small>
                </div>
                <a href="/" style="color:#fbbf24;text-decoration:none;">← Store</a>
            </div>
            {f"<div style='background:#064e3b;color:#6ee7b7;padding:12px;border-radius:8px;margin-bottom:15px;'>{msg}</div>" if msg else ""}

            <form method="post" action="/auto-crawler/run" style="display:grid;gap:12px;">
                <label style="font-size:13px;color:#9ca3af;">Paste Product or Supplier Page Links (1 link per line):</label>
                <textarea name="urls" rows="4" placeholder="https://indiamart.com..." required style="padding:12px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;"></textarea>
                
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                    <select name="sector_name" style="padding:10px;background:#090d16;border:1px solid #374151;color:#fbbf24;border-radius:6px;">
                        <option value="Electronics">Electronics</option>
                        <option value="Garments">Garments</option>
                        <option value="Jewellery">Jewellery</option>
                        <option value="Medicine">Medicine</option>
                        <option value="Industrial">Industrial</option>
                    </select>
                    <input type="number" name="margin_pct" value="30" placeholder="Your Profit Margin (%)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#34d399;font-weight:bold;border-radius:6px;">
                </div>

                <button type="submit" style="padding:14px;background:#10b981;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;font-size:15px;">🚀 Run AI Agent & Auto-Publish Products</button>
            </form>
        </div>
    </body>
    </html>
    """)

@router.post("/auto-crawler/run")
def run_ai_crawler(urls: str = Form(...), sector_name: str = Form(...), margin_pct: float = Form(30)):
    conn = get_conn()
    added = 0
    for raw_url in urls.splitlines():
        u = raw_url.strip()
        if not u.startswith("http"):
            continue
        try:
            title, img, base_p = fetch_live_product_from_url(u)
            sell_p = round(base_p * (1 + margin_pct / 100.0))
            sku = f"AI-{int(time.time())}-{added}"
            conn.execute(
                """INSERT INTO nexora_catalog 
                   (sku, title, sector_name, spec_detail, b2c_price, b2b_price, reseller_margin, stock, badge, rating, img_icon, seller_id, moderation_status)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (sku, title, sector_name, "AI Auto-Sourced | Quality Verified | COD Ready", sell_p, base_p, round(sell_p - base_p, 2), 40, "AI SOURCED", 4.9, "🤖", img, "APPROVED")
            )
            added += 1
        except Exception:
            pass
    conn.commit()
    conn.close()
    return RedirectResponse(url=f"/auto-crawler?msg=AI+Agent+Successfully+Extracted+%26+Published+{added}+Products!", status_code=303)
