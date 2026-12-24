import os
import sqlite3
import time
import secrets

# v3.0 Enterprise Database & Storage Paths
DB_PATH = "nexora_v3_enterprise.db"
PRIVATE_STORAGE_DIR = "private_assets"

def setup_v3_directories():
    """Ganguli Nexora v3.0 ke sabhi modular folders create karta hai."""
    folders = [
        PRIVATE_STORAGE_DIR,
        "nexora_modules",
        "static/css",
        "static/js",
        "templates",
        "storage/uploads",
        "storage/deliverables",
        "storage/sandbox_builds"
    ]
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
    
    init_file = "nexora_modules/__init__.py"
    if not os.path.exists(init_file):
        with open(init_file, "w", encoding="utf-8") as f:
            f.write("# Ganguli Nexora v3.0 Modular Backend\n")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def log_audit(actor: str, action: str, target: str, detail: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO audit_events (actor, action, target, detail, created_at) VALUES (?,?,?,?,?)",
        (actor, action, target, detail, time.strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def is_kill_switch_on(switch_name: str) -> bool:
    conn = get_conn()
    row = conn.execute("SELECT is_active FROM kill_switches WHERE switch_name=?", (switch_name,)).fetchone()
    conn.close()
    return bool(row["is_active"]) if row else False

def init_v3_enterprise_db():
    setup_v3_directories()
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript("""
    -- ==========================================
    -- 1. V3.0 CORE ENTERPRISE TABLES (Blueprint)
    -- ==========================================
    CREATE TABLE IF NOT EXISTS nexora_products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sku TEXT UNIQUE,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        product_type TEXT DEFAULT 'Digital Asset',
        description TEXT,
        price_inr REAL NOT NULL,
        file_path TEXT NOT NULL,
        access_url_or_key TEXT,
        vendor_id TEXT DEFAULT 'GKS_OFFICIAL',
        downloads INTEGER DEFAULT 0,
        rating REAL DEFAULT 4.9,
        moderation_status TEXT DEFAULT 'APPROVED',
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS nexora_factory_jobs (
        ticket_id TEXT PRIMARY KEY,
        client_email TEXT NOT NULL,
        app_name TEXT NOT NULL,
        prompt_spec TEXT NOT NULL,
        estimated_price_inr REAL DEFAULT 1999.0,
        current_stage TEXT DEFAULT '1. Requirement Parsing',
        progress INTEGER DEFAULT 0,
        status TEXT DEFAULT 'IN QUEUE',
        license_key TEXT,
        output_path TEXT,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS nexora_wallets (
        user_email TEXT PRIMARY KEY,
        credit_balance REAL DEFAULT 0.0,
        total_spent REAL DEFAULT 0.0,
        referral_code TEXT UNIQUE
    );

    CREATE TABLE IF NOT EXISTS nexora_licenses (
        license_key TEXT PRIMARY KEY,
        ticket_id TEXT NOT NULL,
        client_email TEXT NOT NULL,
        sandbox_url TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TEXT
    );

    -- ==========================================
    -- 2. V2 COMPATIBILITY & GOVERNANCE TABLES
    -- ==========================================
    CREATE TABLE IF NOT EXISTS sellers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT UNIQUE NOT NULL,
        store_name TEXT NOT NULL,
        kyc_status TEXT DEFAULT 'APPROVED',
        commission_pct REAL DEFAULT 20.0,
        payout_upi_or_bank TEXT
    );

    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_ref TEXT UNIQUE NOT NULL,
        idempotency_key TEXT UNIQUE NOT NULL,
        customer_email TEXT NOT NULL,
        product_id INTEGER NOT NULL,
        amount_inr REAL NOT NULL,
        platform_fee_inr REAL DEFAULT 0,
        seller_net_inr REAL DEFAULT 0,
        payment_status TEXT DEFAULT 'PENDING',
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS entitlements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_ref TEXT NOT NULL,
        customer_email TEXT NOT NULL,
        product_id INTEGER NOT NULL,
        entitlement_type TEXT NOT NULL,
        download_token TEXT UNIQUE,
        token_expires_at INTEGER,
        license_key TEXT,
        access_url TEXT,
        download_count INTEGER DEFAULT 0,
        status TEXT DEFAULT 'ACTIVE',
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS audit_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor TEXT,
        action TEXT,
        target TEXT,
        detail TEXT,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS kill_switches (
        switch_name TEXT PRIMARY KEY,
        is_active INTEGER DEFAULT 0
    );
    """)

    # Initialize Governance Kill Switches
    for sw in ["PAUSE_PUBLISHING", "PAUSE_PAYMENTS", "PAUSE_PAYOUTS", "PAUSE_AI_AGENTS"]:
        cur.execute("INSERT OR IGNORE INTO kill_switches (switch_name, is_active) VALUES (?, 0)", (sw,))

    # Seed v3.0 Storefront Catalog (Migrated from v2)
    if cur.execute("SELECT COUNT(*) FROM nexora_products").fetchone()[0] == 0:
        sample_doc = os.path.join("storage/uploads", "NEXORA_Master_Digital_Bundle.txt")
        with open(sample_doc, "w", encoding="utf-8") as f:
            f.write("NEXORA v3.0 VERIFIED DIGITAL ASSET\nLicensed to Customer.\nAll rights reserved by GKS Industries / NEXORA.")

        catalog = [
            ("NEX-EBK-01", "Complete AI & Digital Business Blueprint + 200 Prompts (eBook)", "eBooks & Documents", "PDF/eBook",
             "Step-by-step startup guide, study notes & ready-to-use AI prompt templates.", 499.0, sample_doc, "", "GKS_OFFICIAL", 120),

            ("NEX-VID-02", "Pro YouTube & Instagram Reels Video Editing Pack (3 Videos)", "Creative & Digital Solutions", "Digital Service",
             "High-retention cuts, motion captions, color grading, sound effects & thumbnail design.", 1499.0, "", "https://nexora.local", "GKS_OFFICIAL", 45),

            ("NEX-BRD-03", "Complete Brand Identity, Logo & UI/UX Design Kit", "Creative & Digital Solutions", "Digital Service",
             "Logo suite, brand guidelines, social media kit & Figma UI/UX wireframes.", 2499.0, "", "https://nexora.local", "GKS_OFFICIAL", 38),

            ("NEX-WEB-04", "Full-Stack Business Website & Admin Panel (Custom Build)", "IT & Technology Solutions", "Web App/SaaS",
             "Fast, SEO-ready responsive website/web app with admin dashboard & payment integration.", 6999.0, "", "https://nexora.local", "GKS_OFFICIAL", 19),

            ("NEX-CRM-05", "GKS Custom CRM, ERP & Billing Desktop Software", "IT & Technology Solutions", "Desktop Software",
             "Complete quotation, invoice, client CRM & business automation software license.", 2999.0, "", "NEX-CRM-9921-GKS2026-PRO", "GKS_OFFICIAL", 64),

            ("NEX-AI-06", "Ganguli AI Automation & SEO Growth Studio (30-Day Pro)", "IT & Technology Solutions", "AI Tool",
             "AI content writer, SEO optimizer, data analytics & workflow automation workspace.", 999.0, "", "https://nexora.local", "GKS_OFFICIAL", 82),

            ("NEX-FRM-07", "Online Exam, Govt Job & Admission Form Fill-up Express Service", "Exam Form & Digital Seva", "Digital Service",
             "Error-free SSC, Railway, Banking, Bihar Govt & University form fill-up + PDF receipt.", 149.0, "", "https://nexora.local", "GKS_OFFICIAL", 215)
        ]
        cur.executemany("""
            INSERT INTO nexora_products
            (sku, title, category, product_type, description, price_inr, file_path, access_url_or_key, vendor_id, downloads, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, [(*c, time.strftime("%Y-%m-%d %H:%M:%S")) for c in catalog])

    conn.commit()
    conn.close()
    print("✅ Ganguli Nexora v3.0 Enterprise DB & Directories Initialized Successfully!")

def issue_digital_entitlement(order_ref: str):
    conn = get_conn()
    order = conn.execute("SELECT * FROM orders WHERE order_ref=?", (order_ref,)).fetchone()
    if not order or order["payment_status"] != "VERIFIED":
        conn.close()
        return None

    existing = conn.execute("SELECT * FROM entitlements WHERE order_ref=?", (order_ref,)).fetchone()
    if existing:
        conn.close()
        return dict(existing)

    prod = conn.execute("SELECT * FROM nexora_products WHERE id=?", (order["product_id"],)).fetchone()
    token = secrets.token_urlsafe(24)
    expires_at = int(time.time()) + 3600
    lic_key = prod["access_url_or_key"] if prod["product_type"] == "Desktop Software" else f"NXA-{secrets.token_hex(2).upper()}-{secrets.token_hex(2).upper()}-{order['id']}"
    acc_url = prod["access_url_or_key"] if prod["product_type"] in ("Web App/SaaS", "AI Tool", "Digital Service") else ""

    conn.execute("""
        INSERT INTO entitlements
        (order_ref, customer_email, product_id, entitlement_type, download_token, token_expires_at, license_key, access_url, created_at)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (order_ref, order["customer_email"], prod["id"], prod["product_type"], token, expires_at, lic_key, acc_url, time.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    log_audit("FULFILMENT_AGENT", "ENTITLEMENT_ISSUED", order_ref, f"Unlocked {prod['title']} for {order['customer_email']}")
    return True

if __name__ == "__main__":
    init_v3_enterprise_db()
