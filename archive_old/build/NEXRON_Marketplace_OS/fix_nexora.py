import pathlib
import sqlite3
import time
import uuid

# 1. Backfill any PAID order that missed an entitlement row
conn = sqlite3.connect("nexora_v2_digital.db")
conn.row_factory = sqlite3.Row
paid_orders = conn.execute(
    "SELECT * FROM orders WHERE payment_status='PAID'"
).fetchall()
created = 0
for o in paid_orders:
    exists = conn.execute(
        "SELECT 1 FROM entitlements WHERE order_ref=?", (o["order_ref"],)
    ).fetchone()
    if not exists:
        prod = conn.execute(
            "SELECT * FROM products WHERE id=?", (o["product_id"],)
        ).fetchone()
        ptype = prod["product_type"] if prod else "DIGITAL_ASSET"
        tok = uuid.uuid4().hex
        lic = "LIC-" + uuid.uuid4().hex[:10].upper()
        conn.execute(
            """INSERT INTO entitlements
               (order_ref, customer_email, product_id, entitlement_type, download_token, token_expires_at, license_key, access_url, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                o["order_ref"],
                o["customer_email"],
                o["product_id"],
                ptype,
                tok,
                "2099-12-31 23:59:59",
                lic,
                f"/download/{tok}",
                time.strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        created += 1
conn.commit()
conn.close()
print(f"BACKFILLED ENTITLEMENTS: {created}")

# 2. Ensure process_checkout always inserts entitlement directly
p = pathlib.Path("nexora_app.py")
s = p.read_text(encoding="utf-8")

old_call = "issue_digital_entitlement(oref)"
new_block = """c2 = get_conn()
    tok = uuid.uuid4().hex
    lic = "LIC-" + uuid.uuid4().hex[:10].upper()
    c2.execute(
        \"\"\"INSERT INTO entitlements
           (order_ref, customer_email, product_id, entitlement_type, download_token, token_expires_at, license_key, access_url, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)\"\"\",
        (oref, email.strip(), product_id, prod["product_type"], tok, "2099-12-31 23:59:59", lic, f"/download/{tok}", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    c2.commit()
    c2.close()"""

if old_call in s:
    s = s.replace(old_call, new_block)
    p.write_text(s, encoding="utf-8")
    print("UPDATED CHECKOUT ROUTE!")
