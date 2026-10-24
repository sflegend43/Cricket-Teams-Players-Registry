import sqlite3

conn = sqlite3.connect('cricket_stats.db')
conn.row_factory = sqlite3.Row
teams = conn.execute("SELECT teamName, country FROM Team").fetchall()
for t in teams:
    count = conn.execute("SELECT COUNT(*) as c FROM Players WHERE LOWER(teamName) = LOWER(?)", (t['teamName'],)).fetchone()['c']
    print(dict(t), "player count:", count)
conn.close()
