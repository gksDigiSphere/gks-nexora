import os

os.makedirs("templates", exist_ok=True)

def el(t, a="", b="", sc=False):
    atr = (" " + a) if a else ""
    return f"<{t}{atr}>" if sc else f"<{t}{atr}>{b}</{t}>"

CSS = (
    "*{box-sizing:border-box;margin:0;padding:0}"
    "body{font-family:'Segoe UI',sans-serif;background:#f4f6fb;color:#0f172a}"
    ".top{background:linear-gradient(90deg,#0f172a,#1e1b4b);color:#fff;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;gap:14px;position:sticky;top:0;z-index:50;box-shadow:0 4px 20px rgba(0,0,0,.15)}"
    ".logo{font-size:22px;font-weight:800;letter-spacing:-.5px;color:#fff;text-decoration:none}"
    ".logo span{color:#38bdf8}"
    ".sbox{flex:1;max-width:540px;display:flex;background:#fff;border-radius:10px;overflow:hidden}"
    ".sbox input{flex:1;border:none;padding:10px 14px;font-size:14px;outline:none;color:#0f172a}"
    ".sbox button{background:#f59e0b;border:none;padding:0 18px;font-weight:700;cursor:pointer;color:#0f172a}"
    ".cats{background:#fff;border-bottom:1px solid #e2e8f0;padding:10px 24px;display:flex;gap:12px;overflow-x:auto;justify-content:center}"
    ".cat{text-decoration:none;color:#334155;font-weight:600;font-size:13px;padding:7px 14px;border-radius:20px;background:#f1f5f9;white-space:nowrap}"
    ".cat:hover{background:#0f172a;color:#fff}"
    ".wrap{max-width:1280px;margin:0 auto;padding:22px 18px}"
    ".banner{background:linear-gradient(120deg,#1d4ed8,#7c3aed,#db2777);color:#fff;border-radius:18px;padding:32px;margin-bottom:24px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:16px}"
    ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(265px,1fr));gap:20px}"
    ".card{background:#fff;border-radius:16px;padding:18px;border:1px solid #e2e8f0;box-shadow:0 4px 14px rgba(15,23,42,.05);display:flex;flex-direction:column;justify-content:space-between;transition:.2s}"
    ".card:hover{transform:translateY(-4px);box-shadow:0 14px 28px rgba(15,23,42,.12)}"
    ".imgbox{height:130px;background:linear-gradient(135deg,#eff6ff,#f5f3ff);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:56px;margin-bottom:12px}"
    ".rate{background:#16a34a;color:#fff;font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px}"
    ".price{font-size:22px;font-weight:800;color:#0f172a;margin:8px 0}"
    ".mrp{font-size:13px;color:#94a3b8;text-decoration:line-through;margin-left:6px;font-weight:500}"
    ".off{font-size:12px;color:#16a34a;font-weight:700;margin-left:6px}"
    ".inp{width:100%;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;margin-bottom:8px}"
    ".buybtn{width:100%;padding:11px;border:none;border-radius:10px;background:linear-gradient(90deg,#f59e0b,#ea580c);color:#fff;font-weight:700;font-size:14px;cursor:pointer}"
    ".buybtn:hover{opacity:.94}"
    ".toast{background:#dcfce7;border:1px solid #22c55e;color:#166534;padding:14px 18px;border-radius:12px;margin-bottom:18px;font-weight:600}"
    ".foot{text-align:center;padding:24px;color:#64748b;font-size:12px;border-top:1px solid #e2e8f0;margin-top:36px;background:#fff}"
)

head = el("head", "", el("meta", 'charset="UTF-8"', sc=True) + el("title", "", "Ganguli Nexora | Online Shopping Store") + el("style", "", CSS))

top = el("div", 'class="top"',
    el("a", 'href="/" class="logo"', "Ganguli<span>Nexora</span>") +
    el("form", 'action="/" method="get" class="sbox"',
        el("input", 'type="text" name="q" placeholder="Search Jewellery, Electronics, Fashion, Pharma..."', sc=True) +
        el("button", 'type="submit"', "Search")
    ) +
    el("div", 'style="font-size:13px;font-weight:600"', "🚚 Free Express Delivery &bull; 100% Genuine")
)

cats = el("div", 'class="cats"',
    el("a", 'href="/?sector=ALL" class="cat"', "🔥 All Deals") +
    el("a", 'href="/?sector=Jewellery" class="cat"', "👑 Gold &amp; Jewellery") +
    el("a", 'href="/?sector=Electronics" class="cat"', "🎧 Mobiles &amp; Electronics") +
    el("a", 'href="/?sector=Garments" class="cat"', "👘 Fashion &amp; Garments") +
    el("a", 'href="/?sector=Medicine" class="cat"', "💊 Healthcare &amp; Pharma") +
    el("a", 'href="#myorders" class="cat"', "📦 Track My Orders")
)

alert = '{% if msg %}' + el("div", 'class="toast"', "🎉 Order Confirmed! {{ msg }}") + '{% endif %}'

banner = el("div", 'class="banner"',
    el("div", "",
        el("div", 'style="font-size:12px;font-weight:700;letter-spacing:1px;opacity:.9"', "GRAND NEXORA SHOPPING FESTIVAL") +
        el("h1", 'style="font-size:32px;margin:6px 0"', "Top Brands. Unbeatable Prices.") +
        el("p", 'style="font-size:14px;opacity:.9"', "Shop certified Jewellery, Smart Tech, Designer Ethnic Wear &amp; Wellness delivered straight to your doorstep.")
    ) +
    el("a", 'href="#shop" style="background:#fff;color:#0f172a;padding:12px 22px;border-radius:10px;font-weight:800;text-decoration:none"', "Shop Now →")
)

cards = (
    '{% for it in items %}' +
    el("div", 'class="card"',
        el("div", "",
            el("div", 'class="imgbox"', "{{ it.10 }}") +
            el("div", 'style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px"',
                el("span", 'class="rate"', "{{ it.9 }} ★") +
                el("span", 'style="font-size:11px;color:#64748b;font-weight:600"', "{{ it.2 }}")
            ) +
            el("h3", 'style="font-size:16px;margin-bottom:4px;color:#0f172a"', "{{ it.1 }}") +
            el("p", 'style="font-size:12px;color:#64748b;line-height:1.4"', "{{ it.3 }}") +
            el("div", 'class="price"', "₹{{ '{:,.0f}'.format(it.4) }}" + el("span", 'class="mrp"', "₹{{ '{:,.0f}'.format(it.4 * 1.25) }}") + el("span", 'class="off"', "20% OFF"))
        ) +
        el("form", 'action="/order" method="post" style="margin-top:8px"',
            el("input", 'type="hidden" name="sku" value="{{ it.0 }}"', sc=True) +
            el("input", 'type="hidden" name="mode" value="E-Commerce Order"', sc=True) +
            el("input", 'type="hidden" name="custom_margin" value="0"', sc=True) +
            el("div", 'style="display:grid;grid-template-columns:70px 1fr;gap:6px"',
                el("input", 'type="number" name="qty" value="1" min="1" max="{{ it.7 if it.7>1 else 1 }}" class="inp"', sc=True) +
                el("input", 'type="text" name="party_name" placeholder="Your Full Name &amp; City" class="inp" required', sc=True)
            ) +
            el("button", 'type="submit" class="buybtn"', "⚡ Buy Now ({{ it.7 }} Left)")
        )
    ) + '{% endfor %}'
)

orders_sec = el("div", 'id="myorders" style="background:#fff;border-radius:16px;padding:20px;margin-top:32px;border:1px solid #e2e8f0"',
    el("h3", 'style="margin-bottom:12px;font-size:18px"', "📦 Recent Customer Orders &amp; Live Dispatch") +
    '{% for r in recent %}' +
    el("div", 'style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #f1f5f9;font-size:14px"',
        el("div", "", el("b", "", "{{ r.3 }}") + " (Qty: {{ r.4 }}) — " + el("span", 'style="color:#64748b"', "{{ r.6 }}")) +
        el("div", "", el("b", 'style="color:#16a34a"', "₹{{ '{:,.0f}'.format(r.5) }}") + " &bull; " + el("span", 'style="font-size:12px;color:#2563eb;font-weight:600"', "{{ r.7 }}"))
    ) +
    '{% else %}' + el("p", 'style="color:#64748b;font-size:13px"', "No orders yet. Be the first to shop today!") + '{% endfor %}'
)

foot = el("div", 'class="foot"', "&copy; 2026 Ganguli Nexora &bull; A GKS Global Ventures Consumer Marketplace. All Rights Reserved.")

open("templates/storefront.html", "w", encoding="utf-8").write("<!DOCTYPE html>" + el("html", 'lang="en"', head + el("body", "", top + cats + el("div", 'class="wrap"', alert + banner + el("h2", 'id="shop" style="margin-bottom:16px;font-size:20px"', "🛍️ Trending Products ({{ sector }})") + el("div", 'class="grid"', cards) + orders_sec) + foot)))
print("PUBLIC CONSUMER STOREFRONT READY!")
