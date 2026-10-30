import sqlite3

conn = sqlite3.connect('cricket_stats.db')
sql = conn.cursor().execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='Players'").fetchone()[0]
print("Players table schema:")
print(sql)

cols = conn.cursor().execute("PRAGMA table_info('Players')").fetchall()
for c in cols:
    print(c)
