import re

print("1. Cleaning teams.js...")
with open("teams.js", "r", encoding="utf-8") as f:
    tjs = f.read()
tjs = tjs.replace("let currentSort = 'team-asc';\n", "")
tjs = tjs.replace("let currentSort = 'team-asc';\r\n", "")
tjs = tjs.replace("// Supports search, sort, local image picking for logos, and dedicated roster navigation.",
                  "// Supports search, local image picking for logos, and dedicated roster navigation.")
tjs = tjs.replace("// Search and Sort inputs", "// Search input")
with open("teams.js", "w", encoding="utf-8") as f:
    f.write(tjs)

print("2. Cleaning admin.html...")
with open("admin.html", "r", encoding="utf-8") as f:
    ahtml = f.read()
ahtml = ahtml.replace("let SERIES = [];\n", "")
ahtml = ahtml.replace("let SERIES = [];\r\n", "")
ahtml = ahtml.replace(', .pill[data-s="RUNNING"], .pill[data-s="running"]', '')
ahtml = ahtml.replace(', .pill[data-s="UPCOMING"], .pill[data-s="upcoming"]', '')
ahtml = ahtml.replace(', .pill[data-s="FINISHED"], .pill[data-s="finished"]', '')
with open("admin.html", "w", encoding="utf-8") as f:
    f.write(ahtml)

print("3. Cleaning series.html...")
with open("series.html", "r", encoding="utf-8") as f:
    shtml = f.read()
shtml = shtml.replace("Manage cricket series, tournaments, team participating squads and status tags.",
                      "Manage cricket series, tournaments, and team participating squads.")
shtml = shtml.replace("Track tournaments, schedule statuses, and select team squads from player rosters.",
                      "Track tournaments and select team squads from player rosters.")
shtml = shtml.replace("Configure tournament details, match format, and participating teams.",
                      "Configure tournament details and participating teams.")
with open("series.html", "w", encoding="utf-8") as f:
    f.write(shtml)

print("4. Cleaning app.py...")
with open("app.py", "r", encoding="utf-8") as f:
    apy = f.read()

# Remove status helpers
dead_status_pattern = r"ALLOWED_SERIES_STATUSES = \{'upcoming', 'running', 'finished'\}\nALLOWED_TRANSITIONS = \{'upcoming': \{'running'\}, 'running': \{'finished'\}, 'finished': set\(\)\}\n\ndef normalize_series_status\(val\):.*?\n    raise ApiError\(f'Invalid series status: \{val\}', 400\)\n"
apy = re.sub(dead_status_pattern, "", apy, flags=re.DOTALL)

# Remove notification routes
dead_notif_routes = r"# -+\n# Notifications Inbox \(Manager\)\n# -+\n@app\.route\('/api/notifications', methods=\['GET'\]\)\n@access\('manager'\)\ndef get_manager_notifications\(\):.*?\n        record_change\(conn, 'notifications', g\.user\['id'\], 'read', scope_user_id=g\.user\['id'\]\)\n        return jsonify\(\{'success': True\}\)\n"
apy = re.sub(dead_notif_routes, "", apy, flags=re.DOTALL)

# Remove notification operations
apy = apy.replace("        conn.execute(\"UPDATE notifications SET senderID = NULL WHERE senderID = ?\", (manager_id,))\n", "")
apy = apy.replace("        conn.execute(\"UPDATE notifications SET senderID = NULL WHERE senderID = ?\", (manager_id,))\r\n", "")

# In submit_squad
notif_submit = """        conn.execute('''
            UPDATE notifications
            SET isRead = 1, readAt = datetime('now')
            WHERE recipientID = ? AND seriesID = ?
        ''', (g.user['id'], series_id))
        record_change(conn, 'notifications', g.user['id'], 'read', scope_user_id=g.user['id'])
"""
apy = apy.replace(notif_submit, "")

# In create_series
notif_create_series = """            # Dispatch notification to active manager
            mgr = conn.execute('''
                SELECT id FROM users
                WHERE role = 'manager' AND status = 'active' AND teamName = ? COLLATE NOCASE
            ''', (t_name,)).fetchone()
            if mgr:
                conn.execute('''
                    INSERT OR IGNORE INTO notifications (recipientID, senderID, type, title, body, seriesID, teamName)
                    VALUES (?, ?, 'squad_request', ?, ?, ?, ?)
                ''', (
                    mgr['id'], g.user['id'],
                    f"Squad Selection Request: {series_name}",
                    f"Your team {t_name} is enrolled in {series_name}. Please submit your 11+ player squad.",
                    series_id, t_name
                ))
                record_change(conn, 'notifications', mgr['id'], 'created', scope_user_id=mgr['id'])
"""
apy = apy.replace(notif_create_series, "")

# In update_series
notif_del_series = "                    conn.execute(\"DELETE FROM notifications WHERE seriesID = ? AND teamName = ? COLLATE NOCASE\", (series_id, old_t))\n"
apy = apy.replace(notif_del_series, "")
notif_del_series_crlf = "                    conn.execute(\"DELETE FROM notifications WHERE seriesID = ? AND teamName = ? COLLATE NOCASE\", (series_id, old_t))\r\n"
apy = apy.replace(notif_del_series_crlf, "")

notif_add_series = """                        mgr = conn.execute('''
                            SELECT id FROM users
                            WHERE role = 'manager' AND status = 'active' AND teamName = ? COLLATE NOCASE
                        ''', (new_t,)).fetchone()
                        if mgr:
                            conn.execute('''
                                INSERT OR IGNORE INTO notifications (recipientID, senderID, type, title, body, seriesID, teamName)
                                VALUES (?, ?, 'squad_request', ?, ?, ?, ?)
                            ''', (
                                mgr['id'], g.user['id'],
                                f"Squad Selection Request: {series_name}",
                                f"Your team {new_t} is enrolled in {series_name}. Please submit your 11+ player squad.",
                                series_id, new_t
                            ))
                            record_change(conn, 'notifications', mgr['id'], 'created', scope_user_id=mgr['id'])
"""
apy = apy.replace(notif_add_series, "")

# In delete_series
notif_del_all = "        conn.execute(\"DELETE FROM notifications WHERE seriesID = ?\", (series_id,))\n"
apy = apy.replace(notif_del_all, "")
notif_del_all_crlf = "        conn.execute(\"DELETE FROM notifications WHERE seriesID = ?\", (series_id,))\r\n"
apy = apy.replace(notif_del_all_crlf, "")

# In register_manager
notif_reg = """        conn.execute('''
            INSERT OR IGNORE INTO notifications (recipientID, senderID, type, title, body, seriesID, teamName)
            VALUES (?, NULL, 'series_update', 'Welcome Team Manager', 'Your manager portal is now active for ' || ?, NULL, ?)
        ''', (manager_id, team_name, team_name))
        record_change(conn, 'notifications', manager_id, 'created', scope_user_id=manager_id)
"""
apy = apy.replace(notif_reg, "")

with open("app.py", "w", encoding="utf-8") as f:
    f.write(apy)

print("5. Done with first batch.")
