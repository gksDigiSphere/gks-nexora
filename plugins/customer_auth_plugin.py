from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import get_conn

router = APIRouter()

def init_customer_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS nexora_customers (
            mobile TEXT PRIMARY KEY,
            full_name TEXT,
            password TEXT,
            address TEXT,
            city_pincode TEXT,
            wallet_points INTEGER DEFAULT 50
        )
    """)
    conn.commit()
    conn.close()

init_customer_db()

@router.get("/account", response_class=HTMLResponse)
def customer_account(mobile: str = "", msg: str = ""):
    user = None
    orders = []
    if mobile.strip():
        conn = get_conn()
        user = conn.execute(
            "SELECT mobile, full_name, address, city_pincode, wallet_points FROM nexora_customers WHERE mobile=?",
            (mobile.strip(),)
        ).fetchone()
        if user:
            orders = conn.execute(
                "SELECT id, item_or_service, qty, amount_inr, status FROM gv_sector_ops WHERE party_name LIKE ? ORDER BY id DESC",
                (f"%{mobile.strip()}%",)
            ).fetchall()
        conn.close()

    if user:
        mob, name, addr, city, pts = user
        ord_html = "".join([
            f"<div style='background:#090d16;padding:12px;border-radius:6px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;'>"
            f"<div><b>#NEX-{o[0]}</b> - {o[1]} (x{o[2]})<br><small style='color:#34d399;'>₹{o[3]:,.0f} • {o[4]}</small></div>"
            f"<a href='/invoice/{o[0]}' style='background:#f59e0b;color:#000;padding:6px 10px;border-radius:4px;text-decoration:none;font-size:12px;font-weight:bold;'>Bill</a></div>"
            for o in orders
        ]) or "<p style='color:#9ca3af;'>No orders placed yet.</p>"

        return HTMLResponse(f"""
        <!DOCTYPE html>
        <html>
        <head><title>{name} | NEXORA Profile</title></head>
        <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
            <div style="max-width:750px;margin:auto;background:#111827;padding:25px;border-radius:12px;border:1px solid #1f2937;">
                <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1f2937;padding-bottom:15px;">
                    <div>
                        <h2 style="margin:0;color:#fbbf24;">👤 {name}</h2>
                        <small style="color:#9ca3af;">Mobile: {mob} | 🎁 NEXORA Coins: <b style="color:#34d399;">{pts}</b></small>
                    </div>
                    <div>
                        <a href="/" style="background:#10b981;color:#000;padding:8px 14px;border-radius:6px;text-decoration:none;font-weight:bold;margin-right:8px;">Shop Now</a>
                        <a href="/account" onclick="localStorage.removeItem('nexora_user')" style="color:#ef4444;text-decoration:none;font-size:14px;">Logout</a>
                    </div>
                </div>

                {f"<p style='background:#064e3b;color:#6ee7b7;padding:10px;border-radius:6px;'>{msg}</p>" if msg else ""}

                <h3 style="color:#fbbf24;margin-top:20px;">📍 Saved Delivery Profile</h3>
                <form method="post" action="/account/update" style="display:grid;gap:10px;">
                    <input type="hidden" name="mobile" value="{mob}">
                    <input type="text" name="full_name" value="{name}" placeholder="Full Name" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                    <input type="text" name="address" value="{addr}" placeholder="House No, Village/Street, Landmark" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                    <input type="text" name="city_pincode" value="{city}" placeholder="City, District & 6-Digit Pincode" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                    <button type="submit" style="padding:10px;background:#f59e0b;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Save Profile & Address</button>
                </form>

                <h3 style="color:#fbbf24;margin-top:25px;">🛍️ My Order History</h3>
                {ord_html}
            </div>
            <script>
                localStorage.setItem('nexora_user', JSON.stringify({{
                    mobile: "{mob}",
                    name: "{name}",
                    address: "{addr}, {city}"
                }}));
            </script>
        </body>
        </html>
        """)

    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head><title>Customer Login & Signup | NEXORA</title></head>
    <body style="font-family:'Segoe UI',sans-serif;background:#090d16;color:#f1f5f9;margin:0;padding:20px;">
        <div style="max-width:420px;margin:40px auto;background:#111827;padding:28px;border-radius:12px;border:2px solid #f59e0b;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px;">
                <h2 style="margin:0;color:#fbbf24;">NEXORA Account</h2>
                <a href="/" style="color:#9ca3af;text-decoration:none;font-size:13px;">← Store</a>
            </div>
            {f"<p style='background:#7f1d1d;color:#fecaca;padding:10px;border-radius:6px;font-size:13px;'>{msg}</p>" if msg else ""}

            <h4 style="margin-bottom:8px;color:#34d399;">Login (Existing Customer)</h4>
            <form method="post" action="/account/login" style="display:grid;gap:10px;margin-bottom:25px;">
                <input type="text" name="mobile" placeholder="10-Digit Mobile Number" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="password" name="password" placeholder="Password" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <button type="submit" style="padding:10px;background:#10b981;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Login to My Profile</button>
            </form>

            <hr style="border-color:#1f2937;">

            <h4 style="margin:15px 0 8px 0;color:#fbbf24;">New Customer? Create Free Account</h4>
            <form method="post" action="/account/register" style="display:grid;gap:10px;">
                <input type="text" name="full_name" placeholder="Full Name" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="mobile" placeholder="Mobile Number" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="password" name="password" placeholder="Create Password" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="address" placeholder="Full Address" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <input type="text" name="city_pincode" placeholder="City & Pincode" required style="padding:10px;background:#090d16;border:1px solid #374151;color:#fff;border-radius:6px;">
                <button type="submit" style="padding:10px;background:#f59e0b;color:#000;border:none;border-radius:6px;font-weight:bold;cursor:pointer;">Create Account (+50 Bonus Coins)</button>
            </form>
        </div>
    </body>
    </html>
    """)

@router.post("/account/register")
def register_customer(full_name: str = Form(...), mobile: str = Form(...), password: str = Form(...), address: str = Form(...), city_pincode: str = Form(...)):
    conn = get_conn()
    conn.execute(
        "INSERT OR REPLACE INTO nexora_customers (mobile, full_name, password, address, city_pincode, wallet_points) VALUES (?,?,?,?,?,50)",
        (mobile.strip(), full_name.strip(), password.strip(), address.strip(), city_pincode.strip())
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url=f"/account?mobile={mobile.strip()}&msg=Welcome+to+NEXORA!+50+Coins+Added", status_code=303)

@router.post("/account/login")
def login_customer(mobile: str = Form(...), password: str = Form(...)):
    conn = get_conn()
    row = conn.execute("SELECT mobile FROM nexora_customers WHERE mobile=? AND password=?", (mobile.strip(), password.strip())).fetchone()
    conn.close()
    if not row:
        return RedirectResponse(url="/account?msg=Invalid+Mobile+or+Password", status_code=303)
    return RedirectResponse(url=f"/account?mobile={mobile.strip()}", status_code=303)

@router.post("/account/update")
def update_customer(mobile: str = Form(...), full_name: str = Form(...), address: str = Form(...), city_pincode: str = Form(...)):
    conn = get_conn()
    conn.execute("UPDATE nexora_customers SET full_name=?, address=?, city_pincode=? WHERE mobile=?", (full_name.strip(), address.strip(), city_pincode.strip(), mobile.strip()))
    conn.commit()
    conn.close()
    return RedirectResponse(url=f"/account?mobile={mobile.strip()}&msg=Profile+Updated+Successfully", status_code=303)
