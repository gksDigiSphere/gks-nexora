import json
import os
import requests
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/ai-labs", tags=["Ganguli AI Labs"])
templates = Jinja2Templates(directory="templates")

CONFIG_FILE = "storage/labs_config.json"
LOCAL_LABS_TASKS = []

def get_labs_config():
    if not os.path.exists(CONFIG_FILE):
        default_cfg = {
            "mode": "local",          # 'local' (Built-in) ya 'external' (Future Link)
            "external_url": "",       # Baad me dusre Ganguli AI Labs ka URL yahan dalega
            "api_key": ""
        }
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            json.dump(default_cfg, f, indent=4)
        return default_cfg

    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_labs_config(mode: str, external_url: str, api_key: str):
    cfg = {
        "mode": mode,
        "external_url": external_url.strip(),
        "api_key": api_key.strip()
    }
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=4)

def send_task_to_labs(order_data: dict):
    cfg = get_labs_config()
    if cfg["mode"] == "external" and cfg["external_url"]:
        try:
            headers = {"Authorization": f"Bearer {cfg['api_key']}"}
            res = requests.post(
                f"{cfg['external_url']}/api/receive-task",
                json=order_data,
                headers=headers,
                timeout=10
            )
            return {"status": "forwarded", "data": res.json()}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    LOCAL_LABS_TASKS.append(order_data)
    return {"status": "local_queued"}

@router.get("/", response_class=HTMLResponse)
async def labs_dashboard(request: Request):
    config = get_labs_config()
    return templates.TemplateResponse(
        "ai_labs/labs_dashboard.html",
        {"request": request, "config": config, "tasks": LOCAL_LABS_TASKS}
    )

@router.post("/run-task")
async def run_task(
    task_type: str = Form(...),
    client_name: str = Form(...),
    notes: str = Form("")
):
    order_data = {
        "task_type": task_type,
        "client_name": client_name,
        "notes": notes,
        "status": "In Progress"
    }
    send_task_to_labs(order_data)
    return RedirectResponse(url="/ai-labs/", status_code=303)

@router.get("/settings", response_class=HTMLResponse)
async def labs_settings_page(request: Request):
    config = get_labs_config()
    return templates.TemplateResponse(
        "ai_labs/labs_settings.html",
        {"request": request, "config": config}
    )

@router.post("/settings")
async def update_labs_settings(
    mode: str = Form("local"),
    external_url: str = Form(""),
    api_key: str = Form("")
):
    save_labs_config(mode, external_url, api_key)
    return RedirectResponse(url="/ai-labs/settings", status_code=303)
