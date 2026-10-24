import sqlite3

conn = sqlite3.connect('cricket_stats.db')
with conn:
    conn.execute("DELETE FROM users WHERE email LIKE 'attacker_%'")
conn.close()
print("Cleaned test attacker accounts.")
