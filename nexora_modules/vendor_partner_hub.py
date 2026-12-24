import time
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from nexora_backend import get_conn, log_audit, is_kill_switch_on

router = APIRouter()

class VendorProductSubmit(BaseModel):
    vendor_email: str
    store_name: str
    title: str
    category: str
    product_type: str = "AI Prompt/eBook"
    description: str
    price_inr: float
    file_path: str

@router.post("/publish-product")
async def vendor_publish_product(item: VendorProductSubmit):
    """External AI creators aur authors ko 80/20 revenue split par product list karne deta hai."""
    if is_kill_switch_on("PAUSE_PUBLISHING"):
        raise HTTPException(status_code=503, detail="New product publishing is paused by Admin.")

    conn = get_conn()
    cur = conn.cursor()
    now = time.strftime("%Y-%m-%d %H:%M:%S")

    # Auto-register or update vendor partner (80% Creator / 20% Platform split)
    cur.execute("""
        INSERT INTO sellers (user_email, store_name, kyc_status, commission_pct)
        VALUES (?, ?, 'APPROVED', 20.0)
        ON CONFLICT(user_email) DO UPDATE SET store_name=excluded.store_name
    """, (item.vendor_email, item.store_name))

    sku = f"VND-{uuid.uuid4().hex[:6].upper()}"
    cur.execute("""
        INSERT INTO nexora_products
        (sku, title, category, product_type, description, price_inr, file_path, vendor_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (sku, item.title, item.category, item.product_type, item.description, item.price_inr, item.file_path, item.vendor_email, now))

    conn.commit()
    conn.close()

    log_audit("VENDOR_HUB", "PRODUCT_PUBLISHED", sku, f"{item.store_name} listed {item.title} at ₹{item.price_inr}")
    return {
        "status": "PUBLISHED",
        "sku": sku,
        "royalty_split": "80% Creator / 20% Nexora Platform",
        "message": "Product is now live on Ganguli Nexora v3.0 Storefront!"
    }

@router.get("/list-vendors")
async def get_all_vendors():
    conn = get_conn()
    vendors = [dict(r) for r in conn.execute("SELECT * FROM sellers").fetchall()]
    conn.close()
    return {"total_vendors": len(vendors), "vendors": vendors}
