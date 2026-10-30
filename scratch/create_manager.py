import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect('cricket_stats.db')
cursor = conn.cursor()

# Remove any old manager for Pakistan Cricket Team if exists
cursor.execute("DELETE FROM users WHERE email = 'manager@pakistan.com' OR (role = 'manager' AND teamName = 'Pakistan Cricket Team')")

pw_hash = generate_password_hash('manager123', method='pbkdf2:sha256')
cursor.execute('''
    INSERT INTO users (fullname, email, password, role, teamName, status)
    VALUES (?, ?, ?, 'manager', 'Pakistan Cricket Team', 'active')
''', ('Pakistan Manager', 'manager@pakistan.com', pw_hash))
conn.commit()
print("Created manager@pakistan.com / manager123")
