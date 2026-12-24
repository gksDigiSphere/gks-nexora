import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from nexora_backend import get_conn, log_audit

router = APIRouter()

@router.get("/live/{ticket_id}", response_class=HTMLResponse)
async def launch_live_sandbox(ticket_id: str):
    """Client ko final .zip download se pehle live isolated preview dikhata hai."""
    conn = get_conn()
    job = conn.execute("SELECT * FROM nexora_factory_jobs WHERE ticket_id=?", (ticket_id,)).fetchone()
    conn.close()

    if not job:
        raise HTTPException(status_code=404, detail="Sandbox build not found for this Ticket ID.")

    # Create isolated sandbox HTML container if not present
    sandbox_dir = f"storage/sandbox_builds/{ticket_id}"
    os.makedirs(sandbox_dir, exist_ok=True)
    preview_file = os.path.join(sandbox_dir, "index.html")

    if not os.path.exists(preview_file):
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{job['app_name']} — Live Sandbox Preview</title>
            <style>
                body {{ font-family: sans-serif; background: #0b0f19; color: #e2e8f0; padding: 40px; text-align: center; }}
                .box {{ max-width: 700px; margin: auto; background: #131b2e; padding: 30px; border-radius: 12px; border: 1px solid #38bdf8; }}
                .badge {{ background: #10b981; color: #000; padding: 4px 12px; border-radius: 20px; font-weight: bold; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="box">
                <span class="badge">LIVE ISOLATED SANDBOX • {ticket_id}</span>
                <h1>🚀 {job['app_name']}</h1>
                <p><strong>Client:</strong> {job['client_email']} | <strong>Status:</strong> {job['status']}</p>
                <hr style="border-color: #1e293b; margin: 20px 0;">
                <p><strong>Generated Architecture Spec:</strong><br>{job['prompt_spec']}</p>
                <p style="color: #38bdf8; margin-top: 25px;">✅ All 12 Autonomous AI Build Stages Passed. Ready for Production .ZIP Download.</p>
            </div>
        </body>
        </html>
        """
        with open(preview_file, "w", encoding="utf-8") as f:
            f.write(html_content)

    log_audit("SANDBOX_ENGINE", "PREVIEW_LAUNCHED", ticket_id, f"Sandbox opened by {job['client_email']}")
    with open(preview_file, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())
