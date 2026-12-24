import pathlib

p = pathlib.Path("nexora_app.py")
s = p.read_text(encoding="utf-8")

start_idx = s.find('@app.get("/download/{token}")')
end_idx = s.find('@app.get("/seller"', start_idx)
if end_idx == -1:
    end_idx = s.find("@app.post(", start_idx)

clean_dl = '''@app.get("/download/{token}")
def download_asset(token: str):
    import os
    from fastapi.responses import FileResponse, Response
    conn = get_conn()
    ent = conn.execute(
        """SELECT e.*, p.title, p.private_file_path, p.access_url_or_key, p.licence_terms
           FROM entitlements e
           LEFT JOIN products p ON e.product_id = p.id
           WHERE e.download_token = ?""",
        (token.strip(),),
    ).fetchone()
    conn.close()
    if not ent:
        return HTMLResponse("<h2>Invalid or Expired Download Token</h2><a href='/my-library'>Back to Library</a>", status_code=404)

    fpath = (ent["private_file_path"] or "").strip()
    if fpath and os.path.isfile(fpath):
        return FileResponse(path=fpath, filename=os.path.basename(fpath))

    acc = (ent["access_url_or_key"] or "").strip()
    if acc.startswith("http://") or acc.startswith("https://"):
        return RedirectResponse(url=acc, status_code=302)

    cert_text = f"""NEXORA DIGITAL ASSET LICENSE & DELIVERY RECEIPT
================================================
Product: {ent['title']}
Order Ref: {ent['order_ref']}
Customer Email: {ent['customer_email']}
License Key: {ent['license_key']}
Access Key / Details: {acc or 'Standard Verified Digital Asset'}
Terms: {ent['licence_terms'] or 'Commercial & Personal Use'}
"""
    safe_name = "".join(c if c.isalnum() else "_" for c in (ent["title"] or "NEXORA_Asset"))[:30]
    return Response(
        content=cert_text,
        media_type="text/plain",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_License.txt"'},
    )

'''

if start_idx != -1 and end_idx != -1:
    s = s[:start_idx] + clean_dl + s[end_idx:]
    p.write_text(s, encoding="utf-8")
    print("SYNTAX_AND_DOWNLOAD_FIXED!")
else:
    print("CHECK_MARKERS:", start_idx, end_idx)
