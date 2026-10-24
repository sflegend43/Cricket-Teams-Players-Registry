import sqlite3

conn = sqlite3.connect('cricket_stats.db')
conn.row_factory = sqlite3.Row
pak = conn.execute("SELECT COUNT(*) as c FROM Players WHERE LOWER(teamName) = 'pakistan'").fetchone()['c']
print("Pakistan players count:", pak)

rows = conn.execute("SELECT playerID, playerName, teamName FROM Players WHERE LOWER(teamName) = 'pakistan' LIMIT 5").fetchall()
for r in rows:
    print(dict(r))

conn.close()
