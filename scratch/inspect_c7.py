import sqlite3

conn = sqlite3.connect('cricket_stats.db')
cursor = conn.cursor()

cursor.execute("SELECT id, email, password FROM users")
rows = cursor.fetchall()

methods = {}
for r in rows:
    pw = r[2]
    method = pw.split(':')[0] if ':' in pw else 'unknown'
    methods[method] = methods.get(method, 0) + 1

print(f"Total users: {len(rows)}")
print(f"Password hashing methods breakdown: {methods}")

cursor.execute("SELECT id, email, password FROM users WHERE id IN (1, 2, 3)")
for r in cursor.fetchall():
    print(f"User {r[0]} ({r[1]}): {r[2][:30]}...")
