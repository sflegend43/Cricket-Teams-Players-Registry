import sqlite3
conn = sqlite3.connect('cricket_stats.db')
cursor = conn.cursor()
cursor.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger';")
for row in cursor.fetchall():
    print(f"Trigger: {row[0]} on {row[1]}:\n{row[2]}\n")
