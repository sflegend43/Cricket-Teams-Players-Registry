import sqlite3
conn = sqlite3.connect('cricket_stats.db')
conn.row_factory = sqlite3.Row
r = conn.execute("SELECT playerID, playerName, teamName FROM Players LIMIT 3").fetchall()
for x in r:
    print(dict(x))
conn.close()
