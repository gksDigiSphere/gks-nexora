import os

os.makedirs("templates", exist_ok=True)

def el(t, a="", b="", sc=False):
    atr = (" " + a) if a else ""
    return f"<{t}{atr}>" if sc else f"<{t}{atr}>{b}</{t}>"

CSS = (
    ":root{--bg:#03060f;--card:rgba(11,18,36,.86);--border:rgba(56,189,248,.34);"
    "--cyan:#38bdf8;--purple:#a855f7;--emerald:#10b981;--text:#f8fafc;--muted:#94a3b8}"
    "*{box-sizing:border-box;margin:0;padding:0}"
    "body{font-family:'Segoe UI',sans-serif;background:radial-gradient(circle at 15% 10%,rgba(56,189,248,.18),transparent 36%),"
    "radial-gradient(circle at 85% 20%,rgba(168,85,247,.2),transparent 42%),var(--bg);color:var(--text);min-height:100vh}"
    ".nav{position:sticky;top:0;z-index:50;backdrop-filter:blur(20px);background:rgba(3,6,15,.9);"
    "border-bottom:1px solid var(--border);padding:14px 28px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}"
    ".brand{font-size:24px;font-weight:800;background:linear-gradient(90deg,#38bdf8,#c084fc,#34d399);-webkit-background-clip:text;-webkit-text-fill-color:transparent}"
    ".btn{padding:8px 15px;border-radius:10px;border:1px solid var(--border);background:rgba(15,23,42,.9);color:#fff;font-weight:600;font-size:13px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:6px}"
    ".btn:hover{border-color:var(--cyan);box-shadow:0 0 20px rgba(56,189,248,.35)}"
    ".btn-p{background:linear-gradient(135deg,#0284c7,#7c3aed);border:none}"
    ".btn-e{background:linear-gradient(135deg,#059669,#0d9488);border:none}"
    ".wrap{max-width:1360px;margin:0 auto;padding:26px 22px}"
    ".hero{background:linear-gradient(135deg,rgba(14,165,233,.16),rgba(168,85,247,.18));border:1px solid rgba(56,189,248,.4);border-radius:22px;padding:28px;margin-bottom:26px;display:grid;grid-template-columns:1.4fr 1fr;gap:24px;align-items:center}"
    ".pill{display:inline-block;padding:4px 11px;border-radius:999px;font-size:11px;font-weight:700;background:rgba(56,189,248,.18);color:var(--cyan);border:1px solid rgba(56,189,248,.38)}"
    ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(315px,1fr));gap:22px}"
    ".card{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:20px;transition:.25s}"
    ".card:hover{transform:translateY(-5px);border-color:#38bdf8;box-shadow:0 20px 44px rgba(56,189,248,.25)}"
    ".ico{font-size:38px;width:64px;height:64px;display:flex;align-items:center;justify-content:center;border-radius:16px;background:rgba(56,189,248,.18);flex-shrink:0}"
    ".prow{display:flex;justify-content:space-between;margin:12px 0;padding:10px;background:rgba(3,6,15,.72);border-radius:10px}"
    "input,select{width:100%;padding:9px 12px;border-radius:9px;border:1px solid rgba(148,163,184,.3);background:rgba(3,6,15,.92);color:#fff;font-size:13px;margin-bottom:8px}"
    ".tbl{width:100%;border-collapse:collapse;font-size:13px}"
    ".tbl th,.tbl td{padding:11px 12px;text-align:left;border-bottom:1px solid rgba(148,163,184,.15)}"
    ".tbl th{color:var(--cyan);font-size:11px;text-transform:uppercase}"
    ".bdg{padding:3px 9px;border-radius:6px;font-size:11px;font-weight:700;background:rgba(168,85,247,.2);color:#d8b4fe}"
)

head = el("head", "", el("meta", 'charset="UTF-8"', sc=True) + el("title", "", "Ganguli Nexora | 8D Spatial Commerce") + el("style", "", CSS))
nav_l = el("div", "", el("div", 'style="font-size:10px;color:#38bdf8;font-weight:700;letter-spacing:.15em"', "A GKS GLOBAL VENTURES ENTERPRISE") + el("div", 'class="brand"', "GANGULI NEXORA &bull; 8D"))
nav_r = el("div", 'style="display:flex;gap:8px;flex-wrap:wrap"',
    el("a", 'href="/?sector=ALL" class="btn"', "All") +
    el("a", 'href="/?sector=Jewellery" class="btn"', "👑 Jewellery") +
    el("a", 'href="/?sector=Electronics" class="btn"', "🎧 Electronics") +
    el("a", 'href="/?sector=Garments" class="btn"', "👘 Garments") +
    el("a", 'href="/?sector=Medicine" class="btn"', "💊 Pharma") +
    el("a", 'href="/workshop" class="btn btn-e"', "🤖 AI Workforce &amp; CEO Workshop")
)
nav = el("div", 'class="nav"', nav_l + nav_r)

alert = '{% if msg %}' + el("div", 'style="background:rgba(16,185,129,.18);border:1px solid #10b981;color:#6ee7b7;padding:12px 18px;border-radius:12px;margin-bottom:18px;font-weight:600"', "✅ {{ msg }}") + '{% endif %}'
hero_l = el("div", "",
    el("span", 'class="pill"', "NEXT-GEN 8D SPATIAL COMMERCE &bull; LIVE GKS GV SYNC") +
    el("h1", 'style="font-size:34px;margin:10px 0 12px"', "Beyond Flipkart, Amazon &amp; Meesho.") +
    el("p", 'style="color:#94a3b8;font-size:15px;line-height:1.6;margin-bottom:18px"', "Shop B2C luxury &amp; tech, launch social reselling with custom profit margins, or execute B2B wholesale trading—powered 24/7 by Ganguli Autonomous AI Agents.") +
    el("a", 'href="#cat" class="btn btn-p"', "🚀 Explore 8D Marketplace") + " " +
    el("a", 'href="/workshop" class="btn"', "🔐 Staff / AI Agent / CEO Login")
)
hero_r = el("div", 'class="card" style="background:rgba(3,6,15,.8)"',
    el("div", 'style="font-size:12px;color:#38bdf8;font-weight:700;margin-bottom:8px"', "⚡ NEXORA AI SHOPPING CO-PILOT") +
    el("p", 'style="font-size:13px;color:#cbd5e1;margin-bottom:12px"', "Every order placed here automatically triggers AI Sales invoicing, inventory allocation, and live sync inside GKS Global Ventures Master Command.") +
    el("div", 'style="display:grid;grid-template-columns:1fr 1fr;gap:10px"',
        el("div", 'style="padding:10px;background:rgba(56,189,248,.1);border-radius:10px"', el("div", 'style="font-size:11px;color:#94a3b8"', "B2C + B2B + RESELL") + el("b", 'style="color:#38bdf8"', "ACTIVE 3-IN-1")) +
        el("div", 'style="padding:10px;background:rgba(16,185,129,.1);border-radius:10px"', el("div", 'style="font-size:11px;color:#94a3b8"', "GKS MASTER DB") + el("b", 'style="color:#34d399"', "SYNCED LIVE"))
    )
)
hero = el("div", 'class="hero"', hero_l + hero_r)

card_item = (
    '{% for it in items %}' +
    el("div", 'class="card"',
        el("div", 'style="display:flex;justify-content:space-between;align-items:center"', el("span", 'class="pill"', "{{ it[8] }}") + el("span", 'style="font-size:12px;color:#fbbf24;font-weight:700"', "★ {{ it[9] }} &bull; {{ it[2] }}")) +
        el("div", 'style="display:flex;gap:14px;align-items:center;margin-top:14px"', el("div", 'class="ico"', "{{ it[10] }}") + el("div", "", el("h3", 'style="font-size:16px;margin-bottom:4px"', "{{ it[1] }}") + el("p", 'style="font-size:12px;color:#94a3b8"', "{{ it[3] }}"))) +
        el("div", 'class="prow"',
            el("div", "", el("span", 'style="font-size:11px;color:#94a3b8"', "B2C Instant") + el("div", 'style="font-size:18px;font-weight:800"', "₹{{ '{:,.0f}'.format(it[4]) }}")) +
            el("div", "", el("span", 'style="font-size:11px;color:#34d399"', "B2B Wholesale") + el("div", 'style="font-size:15px;font-weight:700;color:#34d399"', "₹{{ '{:,.0f}'.format(it[5]) }}")) +
            el("div", "", el("span", 'style="font-size:11px;color:#c084fc"', "Resell Margin") + el("div", 'style="font-size:14px;font-weight:700;color:#c084fc"', "+₹{{ '{:,.0f}'.format(it[6]) }}"))
        ) +
        el("form", 'action="/order" method="post"',
            el("input", 'type="hidden" name="sku" value="{{ it[0] }}"', sc=True) +
            el("select", 'name="mode"',
                el("option", 'value="E-Commerce Order"', "🛒 B2C Express Buy (Amazon/Flipkart)") +
                el("option", 'value="E-Commerce Order (Resell)"', "📲 Social Resell &amp; Earn Margin (Meesho)") +
                el("option", 'value="Wholesale/Retail Trading"', "📦 B2B Bulk Wholesale Trading") +
                el("option", 'value="Client Service / AMC"', "🛠️ Product + AMC Service Plan")
            ) +
            el("div", 'style="display:grid;grid-template-columns:1fr 2fr;gap:8px"',
                el("input", 'type="number" name="qty" value="1" min="1" max="{{ it[7] if it[7]>1 else 1 }}"', sc=True) +
                el("input", 'type="text" name="party_name" placeholder="Your Name / Reseller / Firm" required', sc=True)
            ) +
            el("input", 'type="number" name="custom_margin" value="0" min="0" placeholder="Extra Reseller Margin ₹ (Optional)"', sc=True) +
            el("button", 'type="submit" class="btn btn-p" style="width:100%;justify-content:center"', "⚡ Instant 8D Checkout ({{ it[7] }} in stock)")
        )
    ) + '{% endfor %}'
)

th = el("thead", "", el("tr", "", "".join([el("th", "", x) for x in ["ID", "Sector", "Mode", "Item / Service", "Qty", "Amount", "Buyer / Reseller", "Status"]])))
tb = el("tbody", "", '{% for r in recent %}' + el("tr", "",
    el("td", "", "#{{ r[0] }}") + el("td", "", "{{ r[1] }}") + el("td", "", el("span", 'class="bdg"', "{{ r[2] }}")) +
    el("td", "", "{{ r[3] }}") + el("td", "", "{{ r[4] }}") + el("td", 'style="color:#34d399;font-weight:700"', "₹{{ '{:,.0f}'.format(r[5]) }}") +
    el("td", "", "{{ r[6] }}") + el("td", "", "{{ r[7] }}")
) + '{% else %}' + el("tr", "", el("td", 'colspan="8" style="color:#94a3b8"', "No orders yet. Place first order above!")) + '{% endfor %}')
orders_box = el("div", 'class="card" style="margin-top:28px;overflow-x:auto"', el("h3", 'style="margin-bottom:12px"', "📡 Live GKS Global Ventures Order Stream (Synced with GKS Industries)") + el("table", 'class="tbl"', th + tb))

wrap = el("div", 'class="wrap"', alert + hero + el("h2", 'id="cat" style="margin-bottom:16px"', "🌐 Featured 8D Spatial Catalog ({{ sector }})") + el("div", 'class="grid"', card_item) + orders_box)
open("templates/storefront.html", "w", encoding="utf-8").write("<!DOCTYPE html>" + el("html", 'lang="en"', head + el("body", "", nav + wrap)))
print("PART 1 DONE: templates/storefront.html CREATED!")
import os

os.makedirs("templates", exist_ok=True)

def el(t, a="", b="", sc=False):
    atr = (" " + a) if a else ""
    return f"<{t}{atr}>" if sc else f"<{t}{atr}>{b}</{t}>"

CSS = (
    ":root{--bg:#03060f;--card:rgba(11,18,36,.86);--border:rgba(56,189,248,.34);"
    "--cyan:#38bdf8;--purple:#a855f7;--emerald:#10b981;--text:#f8fafc;--muted:#94a3b8}"
    "*{box-sizing:border-box;margin:0;padding:0}"
    "body{font-family:'Segoe UI',sans-serif;background:radial-gradient(circle at 15% 10%,rgba(56,189,248,.18),transparent 36%),"
    "radial-gradient(circle at 85% 20%,rgba(168,85,247,.2),transparent 42%),var(--bg);color:var(--text);min-height:100vh}"
    ".nav{position:sticky;top:0;z-index:50;backdrop-filter:blur(20px);background:rgba(3,6,15,.9);"
    "border-bottom:1px solid var(--border);padding:14px 28px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}"
    ".brand{font-size:22px;font-weight:800;background:linear-gradient(90deg,#38bdf8,#c084fc,#34d399);-webkit-background-clip:text;-webkit-text-fill-color:transparent}"
    ".btn{padding:8px 15px;border-radius:10px;border:1px solid var(--border);background:rgba(15,23,42,.9);color:#fff;font-weight:600;font-size:13px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:6px}"
    ".btn-p{background:linear-gradient(135deg,#0284c7,#7c3aed);border:none}"
    ".btn-e{background:linear-gradient(135deg,#059669,#0d9488);border:none}"
    ".wrap{max-width:1360px;margin:0 auto;padding:26px 22px}"
    ".card{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:20px;margin-bottom:20px}"
    ".kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:22px}"
    ".kpi{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:18px}"
    "input,select{width:100%;padding:9px 12px;border-radius:9px;border:1px solid rgba(148,163,184,.3);background:rgba(3,6,15,.92);color:#fff;font-size:13px;margin-bottom:8px}"
    ".tbl{width:100%;border-collapse:collapse;font-size:13px}"
    ".tbl th,.tbl td{padding:11px 12px;text-align:left;border-bottom:1px solid rgba(148,163,184,.15)}"
    ".tbl th{color:var(--cyan);font-size:11px;text-transform:uppercase}"
    ".bdg{padding:3px 9px;border-radius:6px;font-size:11px;font-weight:700;background:rgba(168,85,247,.2);color:#d8b4fe}"
)

head = el("head", "", el("meta", 'charset="UTF-8"', sc=True) + el("title", "", "Nexora AI &amp; Human Workshop") + el("style", "", CSS))

g_nav = el("div", 'class="nav"', el("div", 'class="brand"', "GANGULI NEXORA &bull; AI &amp; HUMAN WORKSHOP") + el("a", 'href="/" class="btn"', "← Back to Storefront"))
g_card = el("div", 'class="card"',
    el("h2", 'style="margin-bottom:12px"', "🔐 Sign In to GKS Global Ventures Command") +
    el("form", 'method="get" action="/workshop"',
        el("input", 'type="text" name="role_id" placeholder="Role ID (e.g., CEO-GV, MGR-GV, AI-SALES)" required', sc=True) +
        el("input", 'type="password" name="pwd" placeholder="Passkey" required', sc=True) +
        el("button", 'type="submit" class="btn btn-p" style="width:100%;justify-content:center"', "Authenticate into Workshop")
    )
)
d_th = el("thead", "", el("tr", "", "".join([el("th", "", x) for x in ["Role ID", "Passkey", "Worker / Agent", "Designation", "Type"]])))
d_tb = el("tbody", "", '{% for s in staff_all %}' + el("tr", "", el("td", "", el("code", "", "{{ s[0] }}")) + el("td", "", el("code", "", "{{ s[1] }}")) + el("td", "", "{{ s[2] }}") + el("td", "", "{{ s[3] }}") + el("td", "", el("span", 'class="bdg"', "{{ s[4] }}"))) + '{% endfor %}')
d_card = el("div", 'class="card"', el("h4", 'style="margin-bottom:10px;color:#38bdf8"', "Active GKS GV Workforce IDs &amp; Passkeys") + el("table", 'class="tbl"', d_th + d_tb))
guest_view = g_nav + el("div", 'class="wrap" style="max-width:820px"', g_card + d_card)

a_nav = el("div", 'class="nav"',
    el("div", "", el("div", 'style="font-size:10px;color:#38bdf8;font-weight:700"', "GKS GLOBAL VENTURES &bull; AUTONOMOUS ENTERPRISE WORKSHOP") + el("div", 'class="brand"', "{{ user[1] }} ({{ user[0] }})")) +
    el("div", 'style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"',
        el("form", 'method="post" action="/run-ai" style="margin:0"',
            el("input", 'type="hidden" name="role_id" value="{{ user[0] }}"', sc=True) +
            el("input", 'type="hidden" name="pwd" value="{{ pwd }}"', sc=True) +
            el("button", 'class="btn btn-p"', "⚡ Run Autonomous AI Sales &amp; Marketing Cycle")
        ) +
        el("a", 'href="/" class="btn"', "🌐 Storefront") +
        el("a", 'href="/workshop" class="btn"', "Lock")
    )
)
kpis = el("div", 'class="kpis"',
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "GKS GV Revenue") + el("div", 'style="font-size:26px;font-weight:700;color:#34d399"', "₹{{ '{:,.0f}'.format(orders[1]) }}")) +
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "Synced Orders") + el("div", 'style="font-size:26px;font-weight:700"', "{{ orders[0] }}")) +
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "Autonomous AI Agents") + el("div", 'style="font-size:26px;font-weight:700;color:#c084fc"', "4 Active")) +
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "Authority Tier") + el("div", 'style="font-size:26px;font-weight:700;color:#38bdf8"', "{{ user[4] }}"))
)
t_th = el("thead", "", el("tr", "", "".join([el("th", "", x) for x in ["ID", "AI Agent", "Task &amp; Campaign", "Impact", "Governance"]])))
app_btn = el("form", 'method="post" action="/approve-task" style="margin:0"',
    el("input", 'type="hidden" name="tid" value="{{ t[0] }}"', sc=True) +
    el("input", 'type="hidden" name="role_id" value="{{ user[0] }}"', sc=True) +
    el("input", 'type="hidden" name="pwd" value="{{ pwd }}"', sc=True) +
    el("button", 'class="btn btn-e" style="padding:4px 10px;font-size:11px"', "✓ Approve")
)
gov_c = "{% if t[5]=='PENDING_APPROVAL' and user[4] in ['CEO','MANAGER'] %}" + app_btn + "{% else %}" + el("span", 'class="bdg"', "{{ t[5] }}") + "{% endif %}"
t_tb = el("tbody", "", '{% for t in tasks %}' + el("tr", "",
    el("td", "", "#{{ t[0] }}") + el("td", "", el("span", 'class="bdg"', "{{ t[1] }}")) +
    el("td", "", el("b", "", "{{ t[2] }}") + el("br", "", sc=True) + el("span", 'style="font-size:12px;color:#94a3b8"', "{{ t[3] }}")) +
    el("td", 'style="color:#34d399;font-weight:700"', "{{ t[4] }}") + el("td", "", gov_c)
) + '{% else %}' + el("tr", "", el("td", 'colspan="5" style="color:#94a3b8"', "Click Run Autonomous AI Cycle above to execute AI agents.")) + '{% endfor %}')
t_card = el("div", 'class="card"', el("h3", 'style="margin-bottom:12px"', "🤖 Autonomous AI Execution &amp; Human Manager / CEO Approvals") + el("table", 'class="tbl"', t_th + t_tb))

s_th = el("thead", "", el("tr", "", "".join([el("th", "", x) for x in ["User ID", "Name", "Role", "Type", "Tier", "Status"]])))
s_tb = el("tbody", "", '{% for s in staff_all %}' + el("tr", "", el("td", "", el("code", "", "{{ s[0] }}")) + el("td", "", el("b", "", "{{ s[2] }}")) + el("td", "", "{{ s[3] }}") + el("td", "", el("span", 'class="bdg"', "{{ s[4] }}")) + el("td", "", "{{ s[5] }}") + el("td", "", "{{ s[7] }}")) + '{% endfor %}')
s_card = el("div", 'class="card"', el("h3", 'style="margin-bottom:12px"', "👥 GKS GV Workforce Roster (AI Agents + Human Manager + CEO)") + el("table", 'class="tbl"', s_th + s_tb))

ceo_f = el("div", 'class="card"',
    el("h3", 'style="margin-bottom:12px"', "👑 CEO Control: Provision New Human Employee / AI Agent ID") +
    el("form", 'method="post" action="/add-staff" style="display:grid;grid-template-columns:repeat(5,1fr);gap:10px"',
        el("input", 'type="hidden" name="ceo_id" value="{{ user[0] }}"', sc=True) +
        el("input", 'type="hidden" name="ceo_pwd" value="{{ pwd }}"', sc=True) +
        el("input", 'type="text" name="new_id" placeholder="New ID (e.g. EMP-01)" required', sc=True) +
        el("input", 'type="text" name="new_pwd" placeholder="Passkey" required', sc=True) +
        el("input", 'type="text" name="new_name" placeholder="Full Name / Agent" required', sc=True) +
        el("input", 'type="text" name="new_title" placeholder="Designation" required', sc=True) +
        el("select", 'name="new_type"', el("option", 'value="Human Employee"', "Human Employee") + el("option", 'value="AI Agent"', "AI Agent")) +
        el("button", 'type="submit" class="btn btn-p" style="grid-column:span 5;justify-content:center"', "+ Create ID")
    )
)
ceo_blk = "{% if user[4] == 'CEO' %}" + ceo_f + "{% endif %}"
auth_view = a_nav + el("div", 'class="wrap"', kpis + t_card + s_card + ceo_blk)

body = el("body", "", "{% if not user %}" + guest_view + "{% else %}" + auth_view + "{% endif %}")
open("templates/workshop.html", "w", encoding="utf-8").write("<!DOCTYPE html>" + el("html", 'lang="en"', head + body))
print("PART 2 DONE: templates/workshop.html CREATED!")
