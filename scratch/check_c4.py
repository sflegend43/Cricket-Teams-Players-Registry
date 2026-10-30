import sqlite3

conn = sqlite3.connect('cricket_stats.db')
rows = conn.execute('SELECT playerRole, COUNT(*) as c FROM Players GROUP BY playerRole ORDER BY c DESC').fetchall()
print("Distinct playerRole in Players:")
for r in rows:
    print(f"'{r[0]}': {r[1]}")
