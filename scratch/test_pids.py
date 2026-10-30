import sqlite3
conn = sqlite3.connect('cricket_stats.db')
pids = [r[0] for r in conn.execute("SELECT playerID FROM Players WHERE LOWER(teamName) = 'pakistan cricket team' LIMIT 15").fetchall()]
print("pids:", pids)
q = ','.join('?' * len(pids))
c = conn.execute(f"SELECT COUNT(*) FROM Players WHERE teamName = 'Pakistan Cricket Team' COLLATE NOCASE AND playerID IN ({q})", pids).fetchone()[0]
print("count:", c)
conn.close()
