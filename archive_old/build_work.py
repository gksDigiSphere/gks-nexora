import os

os.makedirs("templates", exist_ok=True)

def el(t, a="", b="", sc=False):
    atr = (" " + a) if a else ""
    return f"<{t}{atr}>" if sc else f"<{t}{atr}>{b}</{t}>"

CSS = (
    ":root{--bg:#03060f;--card:rgba(11,18,36,.88);--border:rgba(56,189,248,.35);"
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
d_tb = el("tbody", "", '{% for s in staff_all %}' + el("tr", "", el("td", "", el("code", "", "{{ s.0 }}")) + el("td", "", el("code", "", "{{ s.1 }}")) + el("td", "", "{{ s.2 }}") + el("td", "", "{{ s.3 }}") + el("td", "", el("span", 'class="bdg"', "{{ s.4 }}"))) + '{% endfor %}')
guest_view = g_nav + el("div", 'class="wrap" style="max-width:820px"', g_card + el("div", 'class="card"', el("h4", 'style="margin-bottom:10px;color:#38bdf8"', "Active GKS GV Workforce IDs &amp; Passkeys") + el("table", 'class="tbl"', d_th + d_tb)))

a_nav = el("div", 'class="nav"',
    el("div", "", el("div", 'style="font-size:10px;color:#38bdf8;font-weight:700"', "GKS GLOBAL VENTURES &bull; AUTONOMOUS ENTERPRISE WORKSHOP") + el("div", 'class="brand"', "{{ user.1 }} ({{ user.0 }})")) +
    el("div", 'style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"',
        el("form", 'method="post" action="/run-ai" style="margin:0"', el("input", 'type="hidden" name="role_id" value="{{ user.0 }}"', sc=True) + el("input", 'type="hidden" name="pwd" value="{{ pwd }}"', sc=True) + el("button", 'class="btn btn-p"', "⚡ Run Autonomous AI Sales &amp; Marketing Cycle")) +
        el("a", 'href="/" class="btn"', "🌐 Storefront") + el("a", 'href="/workshop" class="btn"', "Lock")
    )
)
kpis = el("div", 'class="kpis"',
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "GKS GV Revenue") + el("div", 'style="font-size:26px;font-weight:700;color:#34d399"', "₹{{ '{:,.0f}'.format(orders.1) }}")) +
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "Synced Orders") + el("div", 'style="font-size:26px;font-weight:700"', "{{ orders.0 }}")) +
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "Autonomous AI Agents") + el("div", 'style="font-size:26px;font-weight:700;color:#c084fc"', "4 Active")) +
    el("div", 'class="kpi"', el("span", 'style="font-size:12px;color:#94a3b8"', "Authority Tier") + el("div", 'style="font-size:26px;font-weight:700;color:#38bdf8"', "{{ user.4 }}"))
)
t_th = el("thead", "", el("tr", "", "".join([el("th", "", x) for x in ["ID", "AI Agent", "Task &amp; Campaign", "Impact", "Governance"]])))
app_btn = el("form", 'method="post" action="/approve-task" style="margin:0"', el("input", 'type="hidden" name="tid" value="{{ t.0 }}"', sc=True) + el("input", 'type="hidden" name="role_id" value="{{ user.0 }}"', sc=True) + el("input", 'type="hidden" name="pwd" value="{{ pwd }}"', sc=True) + el("button", 'class="btn btn-e" style="padding:4px 10px;font-size:11px"', "✓ Approve"))
gov_c = "{% if t.5=='PENDING_APPROVAL' and (user.4=='CEO' or user.4=='MANAGER') %}" + app_btn + "{% else %}" + el("span", 'class="bdg"', "{{ t.5 }}") + "{% endif %}"
t_tb = el("tbody", "", '{% for t in tasks %}' + el("tr", "", el("td", "", "#{{ t.0 }}") + el("td", "", el("span", 'class="bdg"', "{{ t.1 }}")) + el("td", "", el("b", "", "{{ t.2 }}") + el("br", "", sc=True) + el("span", 'style="font-size:12px;color:#94a3b8"', "{{ t.3 }}")) + el("td", 'style="color:#34d399;font-weight:700"', "{{ t.4 }}") + el("td", "", gov_c)) + '{% else %}' + el("tr", "", el("td", 'colspan="5" style="color:#94a3b8"', "Click Run Autonomous AI Cycle above to execute AI agents.")) + '{% endfor %}')
s_th = el("thead", "", el("tr", "", "".join([el("th", "", x) for x in ["User ID", "Name", "Role", "Type", "Tier", "Status"]])))
s_tb = el("tbody", "", '{% for s in staff_all %}' + el("tr", "", el("td", "", el("code", "", "{{ s.0 }}")) + el("td", "", el("b", "", "{{ s.2 }}")) + el("td", "", "{{ s.3 }}") + el("td", "", el("span", 'class="bdg"', "{{ s.4 }}")) + el("td", "", "{{ s.5 }}") + el("td", "", "{{ s.7 }}")) + '{% endfor %}')
ceo_f = el("div", 'class="card"',
    el("h3", 'style="margin-bottom:12px"', "👑 CEO Control: Provision New Human Employee / AI Agent ID") +
    el("form", 'method="post" action="/add-staff" style="display:grid;grid-template-columns:repeat(5,1fr);gap:10px"',
        el("input", 'type="hidden" name="ceo_id" value="{{ user.0 }}"', sc=True) + el("input", 'type="hidden" name="ceo_pwd" value="{{ pwd }}"', sc=True) +
        el("input", 'type="text" name="new_id" placeholder="New ID (e.g. EMP-01)" required', sc=True) + el("input", 'type="text" name="new_pwd" placeholder="Passkey" required', sc=True) +
        el("input", 'type="text" name="new_name" placeholder="Full Name / Agent" required', sc=True) + el("input", 'type="text" name="new_title" placeholder="Designation" required', sc=True) +
        el("select", 'name="new_type"', el("option", 'value="Human Employee"', "Human Employee") + el("option", 'value="AI Agent"', "AI Agent")) +
        el("button", 'type="submit" class="btn btn-p" style="grid-column:span 5;justify-content:center"', "+ Create ID")
    )
)
auth_view = a_nav + el("div", 'class="wrap"', kpis + el("div", 'class="card"', el("h3", 'style="margin-bottom:12px"', "🤖 Autonomous AI Execution &amp; Human Manager / CEO Approvals") + el("table", 'class="tbl"', t_th + t_tb)) + el("div", 'class="card"', el("h3", 'style="margin-bottom:12px"', "👥 GKS GV Workforce Roster (AI Agents + Human Manager + CEO)") + el("table", 'class="tbl"', s_th + s_tb)) + "{% if user.4 == 'CEO' %}" + ceo_f + "{% endif %}")
open("templates/workshop.html", "w", encoding="utf-8").write("<!DOCTYPE html>" + el("html", 'lang="en"', head + el("body", "", "{% if not user %}" + guest_view + "{% else %}" + auth_view + "{% endif %}")))
print("PART 3 DONE: templates/workshop.html CREATED!")
