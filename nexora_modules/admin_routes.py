from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from nexora_backend import get_conn, log_audit

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def ceo_command_dashboard(request: Request):
    conn = get_conn()
    total_revenue = conn.execute("SELECT COALESCE(SUM(amount_inr), 0) FROM orders WHERE payment_status='VERIFIED'").fetchone()[0]
    total_products = conn.execute("SELECT COUNT(*) FROM nexora_products").fetchone()[0]
    active_jobs = [dict(r) for r in conn.execute("SELECT * FROM nexora_factory_jobs ORDER BY created_at DESC LIMIT 15").fetchall()]
    kill_switches = [dict(r) for r in conn.execute("SELECT * FROM kill_switches").fetchall()]
    audit_logs = [dict(r) for r in conn.execute("SELECT * FROM audit_events ORDER BY id DESC LIMIT 15").fetchall()]
    conn.close()

    stats = {
        "total_revenue": total_revenue,
        "total_products": total_products,
        "active_builds_count": len(active_jobs)
    }

    try:
        return templates.TemplateResponse("admin.html", {
            "request": request,
            "stats": stats,
            "active_jobs": active_jobs,
            "kill_switches": kill_switches,
            "audit_logs": audit_logs
        })
    except Exception:
        return JSONResponse({
            "ceo_stats": stats,
            "factory_pipeline": active_jobs,
            "kill_switches": kill_switches,
            "recent_audit_logs": audit_logs
        })

@router.post("/toggle-switch")
async def toggle_kill_switch(switch_name: str = Form(...), state: int = Form(...)):
    conn = get_conn()
    conn.execute("UPDATE kill_switches SET is_active=? WHERE switch_name=?", (state, switch_name))
    conn.commit()
    conn.close()
    log_audit("CEO_COMMAND", "KILL_SWITCH_TOGGLED", switch_name, f"Set to {state}")
    return {"status": "UPDATED", "switch": switch_name, "is_active": bool(state)}
