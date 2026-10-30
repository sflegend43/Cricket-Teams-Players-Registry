import sqlite3
conn = sqlite3.connect('cricket_stats.db')
conn.row_factory = sqlite3.Row
for r in conn.execute("PRAGMA table_info(Squad)").fetchall():
    print(dict(r))
print("---")
for r in conn.execute("SELECT * FROM Squad LIMIT 5").fetchall():
    print(dict(r))
conn.close()
