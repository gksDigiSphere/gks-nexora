import os

# 1. Create plugins folder
os.makedirs("plugins", exist_ok=True)
open("plugins/__init__.py", "w", encoding="utf-8").close()

# 2. Create plugin_loader.py
loader_code = """import importlib
import pkgutil
import plugins

def load_all_plugins(app):
    for _, name, _ in pkgutil.iter_modules(plugins.__path__):
        mod = importlib.import_module(f"plugins.{name}")
        if hasattr(mod, "router"):
            app.include_router(mod.router)
            print(f"[NEXORA PLUGIN LOADED] -> {name}")
"""
with open("plugin_loader.py", "w", encoding="utf-8") as f:
    f.write(loader_code)

# 3. Hook plugin loader into nexora_app.py (one-time only)
with open("nexora_app.py", "r", encoding="utf-8") as f:
    app_txt = f.read()

if "load_all_plugins" not in app_txt:
    hook = "\nfrom plugin_loader import load_all_plugins\nload_all_plugins(app)\n\n"
    app_txt = app_txt.replace('if __name__ == "__main__":', hook + 'if __name__ == "__main__":')
    with open("nexora_app.py", "w", encoding="utf-8") as f:
        f.write(app_txt)

# 4. Create first plugin: plugins/ai_chrome_plugin.py
ai_plugin_code = """from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from nexora_backend import ai_auto_source_product, get_conn

router = APIRouter()

def is_ceo_user(role_id: str, pwd: str) -> bool:
    conn = get_conn()
    row = conn.execute(
        "SELECT tier FROM nexora_staff WHERE role_id=? AND password=?",
        (role_id.strip().upper(), pwd.strip())
    ).fetchone()
    conn.close()
    return bool(row and row[0] == "CEO")

@router.post("/control/ai-import")
def plugin_ai_import(
    role_id: str = Form(...),
    pwd: str = Form(...),
    product_urls: str = Form(...),
    sector_name: str = Form("Electronics"),
    margin_percent: float = Form(20.0),
    auto_publish: str = Form("YES")
):
    if not is_ceo_user(role_id, pwd):
        return RedirectResponse(url="/control?ok_msg=ACCESS+DENIED", status_code=303)
    urls = [u.strip() for u in product_urls.splitlines() if u.strip().startswith("http")]
    pub = (auto_publish == "YES")
    cnt = sum(1 for u in urls if ai_auto_source_product(u, sector_name, margin_percent, pub)[0])
    return RedirectResponse(
        url=f"/control?role_id={role_id}&pwd={pwd}&ok_msg=AI+Imported+{cnt}+of+{len(urls)}+Products",
        status_code=303
    )

@router.get("/ai-chrome-bridge")
def plugin_chrome_bridge(url: str, sector: str = "Electronics", margin: float = 20.0, token: str = "gv@2026"):
    if token != "gv@2026":
        return HTMLResponse("<h3>Unauthorized Token</h3>", status_code=401)
    ok, msg = ai_auto_source_product(url, sector, margin, auto_publish=True)
    return HTMLResponse(
        f"<body style='font-family:sans-serif;background:#0f172a;color:#34d399;padding:30px;'>"
        f"<h2>NEXORA AI Plugin</h2><p>{msg}</p>"
        f"<script>setTimeout(()=>window.close(),2500);</script></body>"
    )
"""
with open("plugins/ai_chrome_plugin.py", "w", encoding="utf-8") as f:
    f.write(ai_plugin_code)

print("ALL_PLUGINS_SETUP_SUCCESS")
