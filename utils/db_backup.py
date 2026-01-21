import os
import shutil
from datetime import datetime
from utils.excel_utils import DB_PATH

def backup_db():
    os.makedirs("db/backups", exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join("db", "backups", f"visitors_{stamp}.db")
    shutil.copy2(DB_PATH, dst)
    return dst

def restore_db(from_path: str):
    if not from_path or not os.path.exists(from_path):
        return False
    shutil.copy2(from_path, DB_PATH)
    return True
