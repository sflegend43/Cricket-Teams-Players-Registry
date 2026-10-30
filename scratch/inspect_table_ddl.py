import sqlite3
conn = sqlite3.connect('cricket_stats.db')
c = conn.cursor()
for row in c.execute("SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
    print(f"-- Table: {row[0]}\n{row[1]};\n")
