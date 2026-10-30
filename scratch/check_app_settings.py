import sqlite3

conn = sqlite3.connect('cricket_stats.db')
rows = conn.execute("SELECT key, value, updatedBy, updated FROM app_settings").fetchall()
print("app_settings rows:")
for r in rows:
    print(r)
