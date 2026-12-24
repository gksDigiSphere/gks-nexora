import time
from nexora_backend import get_conn, log_audit

REAL_PRODUCTS = [
    (
        "NX-EXAM-2026",
        "Bihar SSC, BPSC & Railway Complete Master Notes (2026 Edition PDF)",
        "PDF/eBook",
        "eBooks & Documents",
        "450+ pages exam-oriented GK, Bihar Special, Current Affairs & Previous Year Solved Papers in Hindi & English.",
        149.0,
        "NEXORA",
        1,
        "",
        "https://nexora.local",
    ),
    (
        "NX-CARD-PACK",
        "Royal Wedding Invitation, Visiting & PVC ID Card Editable Pack (50+ Designs)",
        "Template Pack",
        "Creative & Digital Solutions",
        "Ready-to-print high-resolution Hindi/English Wedding Cards, Shop Banners & School/Office ID Card templates.",
        299.0,
        "NEXORA",
        1,
        "",
        "https://nexora.local",
    ),
    (
        "NX-BILL-PRO",
        "GanguliVyapar Billing & Stock Manager Software (Lifetime Single PC)",
        "Desktop Software",
        "IT & Technology Solutions",
        "Fast GST/Non-GST invoice generator, barcode billing, customer ledger & daily profit report for Indian shops.",
        999.0,
        "NEXORA",
        1,
        "",
        "LICENSE-GKS-VYAPAR-2026",
    ),
    (
        "NX-SEVA-FORM",
        "Express Govt Exam Form Fill-up & Photo/Signature Resize Service",
        "Digital Service",
        "Exam Form & Digital Seva",
        "Zero-error online form submission for SSC, Railway, BPSC, Bihar Police & University admissions with PDF receipt.",
        99.0,
        "NEXORA",
        1,
        "",
        "https://nexora.local",
    ),
]


def seed_real_catalog():
    conn = get_conn()
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    added = 0
    for sku, title, ptype, cat, desc, price, seller, is_fp, fpath, url_key in REAL_PRODUCTS:
        exists = conn.execute("SELECT id FROM products WHERE sku=?", (sku,)).fetchone()
        if not exists:
            conn.execute(
                """INSERT INTO products
                   (sku, title, product_type, category, description, price_inr, seller_name, is_first_party, private_file_path, access_url_or_key, created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (sku, title, ptype, cat, desc, price, seller, is_fp, fpath, url_key, now),
            )
            added += 1
    conn.commit()
    conn.close()
    log_audit("SYSTEM_BOOTSTRAP", "REAL_CATALOG_LOADED", "NEXORA_STORE", f"Loaded {added} verified real products")
    print(f"✅ Done! Added {added} real products to NEXORA Storefront.")


if __name__ == "__main__":
    seed_real_catalog()
