import os
import pathlib
import shutil

root = pathlib.Path(".")

# 1. Remove temporary fix scripts and python cache folders
temp_files = ["fix_nexora.py", "master_verify_fix.py"]
for tf in temp_files:
    p = root / tf
    if p.exists():
        p.unlink()
        print(f"Removed temp file: {tf}")

for cache_dir in root.rglob("__pycache__"):
    if cache_dir.is_dir():
        shutil.rmtree(cache_dir)
        print(f"Removed cache dir: {cache_dir}")

# 2. Ensure core folders exist
(root / "uploads").mkdir(exist_ok=True)
(root / "backups").mkdir(exist_ok=True)

# 3. Backup current database safely before deployment
db_file = root / "nexora_v2_digital.db"
if db_file.exists():
    shutil.copy2(db_file, root / "backups" / "nexora_v2_digital_clean_backup.db")
    print("Database backed up to: backups/nexora_v2_digital_clean_backup.db")

# 4. Generate clean requirements.txt for live server
reqs = """fastapi
uvicorn
python-multipart
streamlit
pandas
"""
(root / "requirements.txt").write_text(reqs.strip() + "\n", encoding="utf-8")
print("Generated clean requirements.txt")

# 5. Print remaining clean structure
print("\n--- CURRENT CLEAN PROJECT FILES ---")
for item in sorted(root.iterdir()):
    if item.name != "clean_project.py":
        kind = "[DIR] " if item.is_dir() else "[FILE]"
        print(f"{kind} {item.name}")
