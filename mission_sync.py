import os
import sqlite3
from datetime import datetime

DB_PATH = "nexora_v2_digital.db"
MISSION_FILE = "PROJECT_MISSION.md"


def sync_project_mission():
    total_items = 0
    free_ebooks = 0
    auto_services = 0
    tables = []

    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        tables = [
            r[0]
            for r in cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            if r[0] != "sqlite_sequence"
        ]
        if "seller_uploads" in tables:
            total_items = cur.execute(
                "SELECT COUNT(*) FROM seller_uploads"
            ).fetchone()[0]
            auto_services = cur.execute(
                "SELECT COUNT(*) FROM seller_uploads WHERE category LIKE '%AUTO-ENGINE%'"
            ).fetchone()[0]
            free_ebooks = total_items - auto_services
        conn.close()

    template_files = (
        sorted(os.listdir("templates")) if os.path.exists("templates") else []
    )
    now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")

    content = f"""# NEXORA 3D | Ganguli AI Labs Ecosystem

> **Auto-Synced Master Blueprint** — Last Updated: `{now_str}`

---

## 1. Project Intro & Vision
**NEXORA 3D** (powered by **Ganguli AI Labs**) is an autonomous digital storefront, AI project generator, and service execution platform. It bridges instant digital knowledge (free eBooks & technical PDFs) with on-demand software, web/app development, and digital form-filling services.

## 2. Core Mission
- **Democratize Tech & AI:** Provide zero-cost, high-value eBooks and industrial guides directly to learners and builders.
- **Instant On-Demand Build Engine:** Allow any user to search or type any custom software, web, or form requirement and trigger an immediate custom build workflow.
- **Unified Ecosystem:** Seamlessly connect **Storefront**, **Custom Build & Forms**, **My Library**, **Seller Centre**, and **CEO Command** under one modular architecture.

---

## 3. Live System Metrics (Auto-Updated from Database)
- **Total Active Storefront Assets:** `{total_items}`
- **Auto-Engine Industrial & AI Services:** `{auto_services}`
- **Free eBooks & Digital Downloads:** `{free_ebooks}`
- **Active Database Tables:** `{', '.join(tables) if tables else 'Initializing'}`

---

## 4. Modular System Architecture
- `nexora_app.py` — Core FastAPI server & routing hub
- `nexora_backend.py` — Database & business logic engine
- `mission_sync.py` — Automated `PROJECT_MISSION.md` live documentation generator
- `static/css/nexora.css` — 3D Glassmorphism UI & responsive grid styling
- `static/js/auto_engine.js` — Live search project generator, instant filter & 3D WebGL core
- `templates/` — Modular UI views ({', '.join(template_files)})
"""

    with open(MISSION_FILE, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    return total_items


if __name__ == "__main__":
    count = sync_project_mission()
    print(f"PROJECT_MISSION.md synced successfully with {count} total items.")
