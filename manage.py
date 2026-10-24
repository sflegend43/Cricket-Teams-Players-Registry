import argparse
import getpass
import sqlite3
import os
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'cricket_stats.db')

def create_admin(email, fullname=None, password=None):
    if not email:
        print("Error: Email is required.")
        return 1

    if not password:
        password = getpass.getpass("Enter Admin Password: ")
        confirm = getpass.getpass("Confirm Admin Password: ")
        if password != confirm:
            print("Error: Passwords do not match.")
            return 1

    if len(password) < 8:
        print("Error: Password must be at least 8 characters long.")
        return 1

    fullname = fullname or "System Admin"
    pw_hash = generate_password_hash(password)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    with conn:
        existing = conn.execute("SELECT id, role FROM users WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
        if existing:
            conn.execute('''
                UPDATE users SET fullname = ?, password = ?, role = 'admin', teamName = NULL, status = 'active'
                WHERE id = ?
            ''', (fullname, pw_hash, existing['id']))
            print(f"Updated existing user {email} as Admin.")
        else:
            conn.execute('''
                INSERT INTO users (fullname, email, password, role, teamName, status)
                VALUES (?, ?, ?, 'admin', NULL, 'active')
            ''', (fullname, email.lower(), pw_hash))
            print(f"Created new Admin user: {email}")

    conn.close()
    return 0

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="CricketStats Pro CLI Management")
    subparsers = parser.add_subparsers(dest="command")

    admin_parser = subparsers.add_parser("create-admin", help="Create or promote an admin account")
    admin_parser.add_argument("--email", required=True, help="Admin email address")
    admin_parser.add_argument("--name", default="System Admin", help="Admin full name")
    admin_parser.add_argument("--password", help="Admin password (prompts if omitted)")

    args = parser.parse_args()
    if args.command == "create-admin":
        exit(create_admin(args.email, args.name, args.password))
    else:
        parser.print_help()
