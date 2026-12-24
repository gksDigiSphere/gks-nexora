from datetime import datetime
from nexora_backend import get_conn

def sync_with_gks_industries_gv():
    conn = get_conn()
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS gks_enterprise_ledger (id INTEGER PRIMARY KEY AUTOINCREMENT, division TEXT, source_app TEXT, record_type TEXT, summary TEXT, amount_inr REAL, status TEXT, synced_at TEXT)")
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("DELETE FROM gks_enterprise_ledger WHERE source_app='NEXRON-8504'")
    ops = c.execute("SELECT id, sector_name, item_or_service, qty, amount_inr, party_name, status FROM gv_sector_ops").fetchall()
    for o in ops:
        c.execute("INSERT INTO gks_enterprise_ledger (division, source_app, record_type, summary, amount_inr, status, synced_at) VALUES (?,?,?,?,?,?,?)", ("GKS Multi Sector (GV)", "NEXRON-8504", f"Order #{o[0]} ({o[1]})", f"{o[2]} x{o[3]} - {o[5]}", o[4], o[6], now))
    projs = c.execute("SELECT id, client_name, service_name, amount_inr, stage FROM gks_digisphere_projects").fetchall()
    for p in projs:
        c.execute("INSERT INTO gks_enterprise_ledger (division, source_app, record_type, summary, amount_inr, status, synced_at) VALUES (?,?,?,?,?,?,?)", ("GKS DigiSphere", "NEXRON-8504", f"Project #{p[0]}", f"{p[1]} - {p[2]}", p[3], p[4], now))
    c.execute("INSERT INTO nexora_ai_tasks (agent_id, task_type, summary, impact_metric, approval_status, created_at) VALUES (?,?,?,?,?,?)", ("AI-JIN", "GKS Industries Master Sync", f"Synced {len(ops)} NEXRON GV orders & {len(projs)} DigiSphere projects to GKS Industries Master DB.", "100% Live Synced", "AUTO_VERIFIED", now))
    conn.commit()
    conn.close()
    return len(ops), len(projs)

if __name__ == "__main__":
    oc, pc = sync_with_gks_industries_gv()
    print(f"SYNCED {oc} GV ORDERS & {pc} DIGISPHERE PROJECTS!")
