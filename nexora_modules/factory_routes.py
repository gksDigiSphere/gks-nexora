from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from nexora_modules.factory_db import (
    add_job,
    get_all_jobs,
    complete_job_ai,
    advance_job_stage,
)

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.post("/custom-order")
async def create_factory_order(request: Request):
    form = await request.form()
    email = str(form.get("customer_email") or form.get("email") or "client@nexora.ai").strip()
    title = str(form.get("project_title") or form.get("service_name") or form.get("service") or form.get("name") or "Custom AI & Software Build").strip()
    cat = str(form.get("category") or "Enterprise Web/App & AI").strip()
    try:
        budget = float(form.get("budget_inr") or form.get("budget") or 0)
    except Exception:
        budget = 0.0
    brief = str(form.get("client_brief") or form.get("requirements") or form.get("details") or "Full-stack autonomous build").strip()

    bref = add_job(email, title, cat, budget, brief)
    return RedirectResponse(url=f"/factory?created={bref}", status_code=303)

@router.get("/factory")
def factory_dashboard(request: Request, created: str = ""):
    jobs = get_all_jobs()
    total = len(jobs)
    delivered = sum(1 for j in jobs if j["stage_index"] == 11)
    active = total - delivered
    return templates.TemplateResponse(
        "factory.html",
        {
            "request": request,
            "jobs": jobs,
            "total": total,
            "active": active,
            "delivered": delivered,
            "created": created,
        },
    )

@router.post("/factory/advance/{build_ref}")
def advance_stage(build_ref: str):
    advance_job_stage(build_ref)
    return RedirectResponse(url="/factory", status_code=303)

@router.post("/factory/run-ai/{build_ref}")
def run_ai_ship(build_ref: str):
    complete_job_ai(build_ref)
    return RedirectResponse(url="/factory", status_code=303)
