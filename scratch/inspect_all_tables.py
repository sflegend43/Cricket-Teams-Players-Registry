import sqlite3

conn = sqlite3.connect('cricket_stats.db')
cursor = conn.cursor()

# Get all tables
tables = [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]
print("Tables in cricket_stats.db:")
for t in tables:
    cnt = cursor.execute(f"SELECT COUNT(*) FROM `{t}`").fetchone()[0]
    cols = [c[1] for c in cursor.execute(f"PRAGMA table_info(`{t}`)").fetchall()]
    print(f"  {t} ({cnt} rows): {cols}")
