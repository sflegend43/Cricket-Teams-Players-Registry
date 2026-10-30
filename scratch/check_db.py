import sqlite3

conn = sqlite3.connect('cricket_stats.db')
cursor = conn.cursor()

tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
for (t,) in tables:
    cols = cursor.execute(f"PRAGMA table_info({t})").fetchall()
    col_names = [f"{c[1]} ({c[2]})" for c in cols]
    print(f"Table: {t}")
    print("  Columns:", ", ".join(col_names))
