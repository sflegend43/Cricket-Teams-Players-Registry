import os
import re

def clean_app_py():
    with open('app.py', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix orphan lines 998-999
    # if final:\n                 (actor['id'], series_id))
    content = re.sub(r'    if final:\s*\(actor\[\'id\'\],\s*series_id\)\)\s*', '', content)

    # 2. Remove backfill_squad_requests calls
    content = re.sub(r'        backfill_squad_requests\(conn, manager_id, mgr\[\'teamName\'\], g\.user\[\'id\'\]\)\r?\n', '', content)
    content = re.sub(r'        backfill_squad_requests\(conn, uid, inv\[\'teamName\'\], inv\[\'createdBy\'\]\)\r?\n', '', content)

    # 3. Remove backfill_squad_requests definition
    backfill_pattern = r'def backfill_squad_requests\(conn, manager_id, team_name, sender_id\):[\s\S]*?record_change\(conn, \'notifications\', manager_id, \'created\', scope_user_id=manager_id\)\r?\n'
    content = re.sub(backfill_pattern, '', content)

    # 4. Remove notification creation in update_series
    notif_in_update = r'                    mgr = conn\.execute\(\'\'\'[\s\S]*?record_change\(conn, \'notifications\', mgr\[\'id\'\], \'created\', scope_user_id=mgr\[\'id\'\]\)\r?\n'
    content = re.sub(notif_in_update, '', content)

    with open('app.py', 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print("app.py cleaned.")

def clean_series_js():
    with open('series.js', 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove STL
    content = re.sub(r'\s*const STL = \{ upcoming: "Upcoming", running: "Running", finished: "Finished" \};\s*', '\n', content)

    # Remove menu: null, from state
    content = re.sub(r'\s*menu: null,\s*', '\n', content)

    # Remove if (a === 'menu') { ... }
    content = re.sub(r'if \(a === \'menu\'\) \{[\s\S]*?return;\s*\}', '', content)

    # Remove if (a === 'set') { ... }
    content = re.sub(r'if \(a === \'set\'\) \{[\s\S]*?return;\s*\}', '', content)

    # Remove click listener for state.menu
    content = re.sub(r'document\.addEventListener\(\'click\',\s*\(e\)\s*=>\s*\{[\s\S]*?if\s*\(state\.menu !== null[\s\S]*?\}\s*\}\);\s*', '', content)

    # Remove keydown listener for state.menu
    content = re.sub(r'document\.addEventListener\(\'keydown\',\s*\(e\)\s*=>\s*\{[\s\S]*?if\s*\(e\.key === \'Escape\' && state\.menu !== null[\s\S]*?\}\s*\}\);\s*', '', content)

    # Remove handleSetStatus
    content = re.sub(r'async function handleSetStatus\(seriesId, newStatus\) \{[\s\S]*?\n    \}\s*', '\n', content)

    # Remove updateStatusDot
    content = re.sub(r'function updateStatusDot\(\) \{[\s\S]*?\n    \}\s*', '\n', content)

    with open('series.js', 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print("series.js cleaned.")

def clean_app_css():
    with open('app.css', 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove from .stwrap up to .tag
    css_dead_pattern = r'\.stwrap\s*\{[\s\S]*?\.menu button i\s*\{[\s\S]*?\}\s*'
    content = re.sub(css_dead_pattern, '', content)

    with open('app.css', 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print("app.css cleaned.")

def clean_tests():
    with open('tests/test_rbac_constraints.py', 'r', encoding='utf-8') as f:
        content = f.read()

    content = content.replace("client.get('/api/notifications', headers={'Authorization': f'Bearer {mgr_token}'})",
                              "client.get('/api/me', headers={'Authorization': f'Bearer {mgr_token}'})")

    with open('tests/test_rbac_constraints.py', 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print("tests cleaned.")

def update_migrations():
    with open('migrations.py', 'r', encoding='utf-8') as f:
        content = f.read()

    if 'Running migration 14' not in content:
        target = '    conn.close()\n    print("All migrations executed successfully.")'
        replacement = '''    # Migration 14: Drop notifications table and clean notification change_log entries
    if current_version < 14:
        print("Running migration 14: dropping notifications table...")
        with conn:
            conn.execute("DROP TABLE IF EXISTS notifications")
            conn.execute("DELETE FROM change_log WHERE entity = 'notifications'")
            conn.execute("INSERT INTO schema_version (version) VALUES (14)")
        print("Migration 14 complete.")

    conn.close()
    print("All migrations executed successfully.")'''
        content = content.replace(target, replacement)
        with open('migrations.py', 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
        print("migrations.py updated.")

if __name__ == '__main__':
    clean_app_py()
    clean_series_js()
    clean_app_css()
    clean_tests()
    update_migrations()
