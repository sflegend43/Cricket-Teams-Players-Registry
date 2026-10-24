import shutil
import os
import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'cricket_stats.db')
BACKUP_DIR = os.path.join(BASE_DIR, 'backups')
os.makedirs(BACKUP_DIR, exist_ok=True)

if os.path.exists(DB_PATH):
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(BACKUP_DIR, f'cricket_stats_backup_{ts}.db')
    shutil.copy2(DB_PATH, backup_file)
    print(f"Backed up {DB_PATH} to {backup_file}")
else:
    print(f"DB not found at {DB_PATH}")
