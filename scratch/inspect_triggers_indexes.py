import sqlite3
conn = sqlite3.connect('cricket_stats.db')
c = conn.cursor()
print('=== TRIGGERS ===')
for row in c.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'").fetchall():
    print(f"{row[0]}:\n{row[1]}\n")
print('=== INDEXES ===')
for row in c.execute("SELECT name, sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL").fetchall():
    print(f"{row[0]}:\n{row[1]}\n")
