import sqlite3
conn = sqlite3.connect('cricket_stats.db')
print([r[0] for r in conn.execute("SELECT playerName FROM Players WHERE teamName LIKE '%Pakistan%' LIMIT 10").fetchall()])
