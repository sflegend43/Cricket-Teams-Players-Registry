import sqlite3

conn = sqlite3.connect("file:dossier_work/db_copy.sqlite?mode=ro", uri=True)
c = conn.cursor()

print("=== ADMIN USERS ===")
c.execute("SELECT id, fullname, email, role, teamName, status, created, lastLogin FROM users WHERE role='admin'")
for r in c.fetchall():
    print(r)

print("\n=== MANAGERS ===")
c.execute("SELECT id, fullname, email, role, teamName, status, created, lastLogin FROM users WHERE role='manager'")
for r in c.fetchall():
    print(r)

print("\n=== NON-ATTACKER FANS ===")
c.execute("SELECT id, fullname, email, role, teamName, status, created, lastLogin FROM users WHERE role='fan' AND email NOT LIKE 'attacker%'")
for r in c.fetchall():
    print(r)

print(f"\nTotal users: {c.execute('SELECT COUNT(*) FROM users').fetchone()[0]}")
print(f"Total attacker test users: {c.execute('SELECT COUNT(*) FROM users WHERE email LIKE \"attacker%\"').fetchone()[0]}")
