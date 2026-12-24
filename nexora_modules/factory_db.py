import os
import json
import sqlite3
from datetime import datetime

DB_PATH = "nexora_v2_digital.db"
DELIVERY_DIR = "deliverables"

STAGES = [
    "01. Client Intake & Scope",
    "02. System Architecture",
    "03. UI/UX 3D Wireframing",
    "04. Core Backend Engine",
    "05. AI Model Integration",
    "06. Database & Security",
    "07. API & Bridge Wiring",
    "08. Automated QA Testing",
    "09. Performance Tuning",
    "10. Security Gate Audit",
    "11. CEO Release Sign-Off",
    "12. Delivered to Client Library"
]

def init_factory_db():
    os.makedirs(DELIVERY_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS nexora_factory_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            build_ref TEXT UNIQUE,
            customer_email TEXT,
            project_title TEXT,
            category TEXT,
            budget_inr REAL DEFAULT 0,
            client_brief TEXT,
            stage_index INTEGER DEFAULT 0,
            current_stage TEXT,
            qa_gate TEXT DEFAULT 'PENDING',
            security_gate TEXT DEFAULT 'PENDING',
            ceo_gate TEXT DEFAULT 'PENDING',
            deliverable_file TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_job(email, title, cat, budget, brief):
    init_factory_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cur.execute("""
        INSERT INTO nexora_factory_jobs
        (customer_email, project_title, category, budget_inr, client_brief, stage_index, current_stage, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?)
    """, (email, title, cat, budget, brief, STAGES[0], now_str, now_str))
    jid = cur.lastrowid
    bref = f"NXF-{2000 + jid}"
    cur.execute("UPDATE nexora_factory_jobs SET build_ref=? WHERE id=?", (bref, jid))
    conn.commit()
    conn.close()
    return bref

def get_all_jobs():
    init_factory_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute("SELECT * FROM nexora_factory_jobs ORDER BY id DESC").fetchall()]
    conn.close()
    return rows

def complete_job_ai(build_ref):
    init_factory_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    job = conn.execute("SELECT * FROM nexora_factory_jobs WHERE build_ref=?", (build_ref,)).fetchone()
    if job:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        out_name = f"{build_ref}_ENTERPRISE_PACKAGE.json"
        with open(os.path.join(DELIVERY_DIR, out_name), "w", encoding="utf-8") as f:
            json.dump({"build_ref": build_ref, "title": job["project_title"], "stages": STAGES, "delivered_at": now_str}, f, indent=2)
        conn.execute("""
            UPDATE nexora_factory_jobs
            SET stage_index=11, current_stage=?, qa_gate='PASS', security_gate='PASS',
                ceo_gate='APPROVED', deliverable_file=?, updated_at=?
            WHERE build_ref=?
        """, (STAGES[11], out_name, now_str, build_ref))
        conn.commit()
    conn.close()

def advance_job_stage(build_ref):
    init_factory_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    job = conn.execute("SELECT * FROM nexora_factory_jobs WHERE build_ref=?", (build_ref,)).fetchone()
    if job:
        idx = min(job["stage_index"] + 1, 11)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        qa = "PASS" if idx >= 7 else job["qa_gate"]
        sec = "PASS" if idx >= 9 else job["security_gate"]
        ceo = "APPROVED" if idx >= 10 else job["ceo_gate"]
        conn.execute("""
            UPDATE nexora_factory_jobs
            SET stage_index=?, current_stage=?, qa_gate=?, security_gate=?, ceo_gate=?, updated_at=?
            WHERE build_ref=?
        """, (idx, STAGES[idx], qa, sec, ceo, now_str, build_ref))
        conn.commit()
    conn.close()
