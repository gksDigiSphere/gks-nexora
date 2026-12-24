import os
import time
from fastapi import APIRouter, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from nexora_backend import get_conn, place_nexora_order, update_order_evidence

router = APIRouter()

os.makedirs("static/uploads", exist_ok=True)

@router.get("/add-product", response_class=HTMLResponse)
def add_product_page(msg: str = ""):
    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>Upload Real Product | NEXORA</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
        <div style="max-width:550px;margin:auto;background:#111827;padding:28px;border-radius:12px;border:2px solid #f59e0b;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px;">
                <h2 style="margin:0;color:#fbbf24;">📸 Upload Product & Photo</h2>
                <a href="/" style="color:#34d399;text-decoration:none;">← Back to Store</a>
            </div>
            {f"<p style='background:#064e3b;color:#6ee7b7;padding:10px;border-radius:6px;'>{msg}</p>" if msg else ""}

            <form method="post" action="/add-product" enctype="multipart/form-data" style="display:grid;gap:12px;">
                <input type="text" name="title" placeholder="Product Name (e.g. Banarasi Silk Saree)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <select name="sector_name" style="padding:10px;background:#090d16;border:1px solid #374151;color:#fbbf24;border-radius:6px;">
                    <option value="Electronics">Electronics</option>
                    <option value="Garments">Garments</option>
                    <option value="Jewellery">Jewellery</option>
                    <option value="Medicine">Medicine</option>
                    <option value="Industrial">Industrial</option>
                </select>
                <input type="text" name="spec_detail" placeholder="Details / Size / Warranty (e.g. Pure Cotton, 1 Yr Warranty)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                    <input type="number" name="b2c_price" placeholder="Customer Price (₹)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                    <input type="number" name="b2b_price" placeholder="Wholesale Price (₹)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                </div>
                <input type="number" name="stock" value="25" placeholder="Stock Quantity" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <label style="font-size:13px;color:#9ca3af;">Choose Product Photo (from Computer/Phone):</label>
                <input type="file" name="photo" accept="image/*" style="padding:8px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="image_url" placeholder="OR Paste Image Link (https://...)" style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <button type="submit" style="padding:12px;background:#10b981;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Publish Live to NEXORA Store</button>
            </form>
        </div>
    </body>
    </html>
    """)

@router.post("/add-product")
async def save_real_product(
    title: str = Form(...),
    sector_name: str = Form(...),
    spec_detail: str = Form(...),
    b2c_price: float = Form(...),
    b2b_price: float = Form(...),
    stock: int = Form(20),
    image_url: str = Form(""),
    photo: UploadFile = File(None)
):
    final_img = image_url.strip() or "https://unsplash.com"
    if photo and photo.filename:
        ext = os.path.splitext(photo.filename)[1] or ".jpg"
        fname = f"prod_{int(time.time())}{ext}"
        fpath = os.path.join("static", "uploads", fname)
        with open(fpath, "wb") as f:
            f.write(await photo.read())
        final_img = f"/static/uploads/{fname}"

    sku = f"NEX-{int(time.time())}"
    conn = get_conn()
    conn.execute(
        """INSERT INTO nexora_catalog 
           (sku, title, sector_name, spec_detail, b2c_price, b2b_price, reseller_margin, stock, badge, rating, img_icon, seller_id, moderation_status)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (sku, title.strip(), sector_name, spec_detail.strip(), b2c_price, b2b_price, round(b2c_price - b2b_price, 2), stock, "NEW ARRIVAL", 4.9, "🛍️", final_img, "APPROVED")
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/add-product?msg=Product+Published+Live+with+Photo!", status_code=303)

@router.get("/resell", response_class=HTMLResponse)
def resell_portal(sku: str = "", msg: str = ""):
    conn = get_conn()
    items = conn.execute("SELECT sku, title, b2c_price, spec_detail FROM nexora_catalog WHERE moderation_status='APPROVED'").fetchall()
    conn.close()

    options = "".join([
        f"<option value='{i[0]}' {'selected' if i[0]==sku else ''}>{i[1]} — Base Price: ₹{i[2]:,.0f}</option>"
        for i in items
    ])

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>Resell & Earn Margin | NEXORA</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
        <div style="max-width:560px;margin:auto;background:#111827;padding:28px;border-radius:12px;border:2px solid #10b981;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px;">
                <h2 style="margin:0;color:#34d399;">💰 Meesho-Style Resell & Earn</h2>
                <a href="/" style="color:#fbbf24;text-decoration:none;">← Store</a>
            </div>
            <p style="font-size:13px;color:#9ca3af;">Select any NEXORA product, add your own profit margin, and place the COD order for your customer. We deliver directly to your customer!</p>
            {f"<p style='background:#064e3b;color:#6ee7b7;padding:10px;border-radius:6px;'>{msg}</p>" if msg else ""}

            <form method="post" action="/resell/order" style="display:grid;gap:11px;">
                <select name="sku" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                    {options}
                </select>
                <input type="number" name="custom_margin" placeholder="Your Profit Margin (₹ e.g. 250)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#34d399;font-weight:bold;border-radius:6px;">
                <input type="text" name="reseller_name" placeholder="Your Reseller Name / Shop Name" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="reseller_upi" placeholder="Your UPI ID (for Margin Payout)" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <hr style="border-color:#1f2937;width:100%;">
                <input type="text" name="customer_name" placeholder="Customer Full Name" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="customer_mobile" placeholder="Customer Mobile Number" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="customer_address" placeholder="Customer Full Address & Pincode" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="number" name="qty" value="1" min="1" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <button type="submit" style="padding:12px;background:#f59e0b;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Place Reseller COD Order</button>
            </form>
        </div>
    </body>
    </html>
    """)

@router.post("/resell/order")
def place_resell_order(
    sku: str = Form(...),
    custom_margin: float = Form(...),
    reseller_name: str = Form(...),
    reseller_upi: str = Form(...),
    customer_name: str = Form(...),
    customer_mobile: str = Form(...),
    customer_address: str = Form(...),
    qty: int = Form(1)
):
    party = f"{customer_name.strip()} | Mob: {customer_mobile.strip()} | Addr: {customer_address.strip()} [Reseller: {reseller_name.strip()} | Margin: ₹{custom_margin} | UPI: {reseller_upi.strip()}]"
    ok, msg = place_nexora_order(sku, "Reseller COD Order", qty, party, custom_margin)
    if not ok:
        return RedirectResponse(url=f"/resell?msg={msg}", status_code=303)

    conn = get_conn()
    row = conn.execute("SELECT id FROM gv_sector_ops ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    oid = row[0] if row else 1
    update_order_evidence(oid, "RESELLER_COD", f"Reseller Margin ₹{custom_margin} ({reseller_upi})", "RESELLER_PORTAL")
    return RedirectResponse(url=f"/order-success/{oid}?mode=RESELLER_COD", status_code=303)
