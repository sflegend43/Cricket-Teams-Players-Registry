import sqlite3

conn = sqlite3.connect('cricket_stats.db')
c = conn.execute("SELECT COUNT(*) FROM Squad").fetchone()[0]
rows = conn.execute("SELECT * FROM Squad").fetchall()
print(f"SELECT COUNT(*) FROM Squad: {c}")
for r in rows:
    print(r)
