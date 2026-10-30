import sqlite3

conn = sqlite3.connect('cricket_stats.db')
c = conn.cursor()
c.execute("SELECT type, name, sql FROM sqlite_master WHERE sql LIKE '%Series%'")
for r in c.fetchall():
    print(r[0], r[1])
    print(r[2])
    print('-'*50)
