import sqlite3

conn = sqlite3.connect('cricket_stats.db')
rows = conn.execute("SELECT id, fullname, email, role, teamName, status, substr(password, 1, 20) as pfx FROM users").fetchall()
print(f"Total users in DB: {len(rows)}")
for r in rows:
    print(r)
