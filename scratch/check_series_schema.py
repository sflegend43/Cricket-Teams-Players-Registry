import sqlite3

conn = sqlite3.connect('cricket_stats.db')
c = conn.cursor()
c.execute("SELECT sql FROM sqlite_master WHERE name='Series'")
print("Series table DDL:")
print(c.fetchone()[0])

print("\nSeries sample rows:")
c.execute("SELECT * FROM Series LIMIT 3")
cols = [d[0] for d in c.description]
print("Columns:", cols)
for row in c.fetchall():
    print(dict(zip(cols, row)))
