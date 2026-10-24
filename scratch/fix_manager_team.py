import sqlite3

conn = sqlite3.connect('cricket_stats.db')
with conn:
    conn.execute("UPDATE users SET teamName = 'Pakistan Cricket Team' WHERE email = 'manager@pakistan.com'")
    # Also remove duplicate 'Pakistan' and 'Australia' stub teams if they were added
    conn.execute("DELETE FROM Players WHERE playerID = 'P1' AND teamName = 'Pakistan'")
    conn.execute("DELETE FROM Team WHERE teamName = 'Pakistan'")
    conn.execute("DELETE FROM Team WHERE teamName = 'Australia'")
conn.close()
print("Updated manager team to 'Pakistan Cricket Team'.")
