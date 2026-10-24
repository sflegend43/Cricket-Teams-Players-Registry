import sqlite3

conn = sqlite3.connect('cricket_stats.db')
conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, fullname, email, role, teamName, status FROM users").fetchall()
for r in rows:
    print(dict(r))
conn.close()
