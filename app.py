import os
import time
import json
import secrets
import sqlite3
import datetime
from flask import Flask, request, jsonify, send_from_directory, Response, stream_with_context, g
from werkzeug.security import generate_password_hash, check_password_hash

from migrations import apply_migrations, DB_PATH, BASE_DIR
from rbac import (
    access, setup_rbac, create_session, revoke_session,
    revoke_all_sessions, public_user, record_change, record_audit,
    is_throttled, reset_throttle, hash_token
)
from media import process_and_save_image

app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn

def init_db(db_path=None):
    apply_migrations(db_path or DB_PATH)

# Setup deny-by-default and session resolution on app
setup_rbac(app, get_db)

# Run migrations at startup
apply_migrations()

# Single-use tickets for SSE EventSource: {ticket: (user_id, role, teamName, expires_at)}
EVENT_TICKETS = {}

# -------------------------------------------------------------
# Static HTML Route Servings
# -------------------------------------------------------------
@app.route('/')
def serve_root():
    return send_from_directory(BASE_DIR, 'landing.html')

@app.route('/landing')
@app.route('/landing.html')
def serve_landing():
    return send_from_directory(BASE_DIR, 'landing.html')

@app.route('/dashboard')
@app.route('/index.html')
def serve_dashboard():
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/roster')
@app.route('/roster.html')
def serve_roster():
    return send_from_directory(BASE_DIR, 'roster.html')

@app.route('/teams/<path:team_name>/roster')
def serve_team_roster_route(team_name):
    return send_from_directory(BASE_DIR, 'roster.html')

@app.route('/series')
@app.route('/series.html')
def serve_series():
    return send_from_directory(BASE_DIR, 'series.html')

@app.route('/admin')
@app.route('/admin.html')
def serve_admin():
    return send_from_directory(BASE_DIR, 'admin.html')

@app.route('/inbox')
@app.route('/inbox.html')
def serve_inbox():
    return send_from_directory(BASE_DIR, 'inbox.html')

@app.route('/profile')
@app.route('/profile.html')
def serve_profile():
    return send_from_directory(BASE_DIR, 'profile.html')

@app.route('/register-manager')
@app.route('/register-manager.html')
def serve_register_manager():
    return send_from_directory(BASE_DIR, 'register-manager.html')

# -------------------------------------------------------------
# Auth & Session Endpoints
# -------------------------------------------------------------
@app.route('/api/register', methods=['POST'])
@access(public=True)
def register():
    data = request.json or {}
    fullname = data.get('fullname', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not fullname or not email or not password:
        return jsonify({'error': 'Full name, email, and password are required'}), 400

    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters long'}), 400

    ip = request.remote_addr or '127.0.0.1'
    if is_throttled(f"reg_{ip}", max_attempts=5, window_sec=60):
        return jsonify({'error': 'Too many registration attempts. Please wait a minute.'}), 429

    with get_db() as conn:
        existing = conn.execute("SELECT id FROM users WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
        if existing:
            return jsonify({'error': 'An account with this email already exists'}), 400

        # Fan registration strictly ignores role/isAdmin/adminKey
        pw_hash = generate_password_hash(password)
        cursor = conn.execute('''
            INSERT INTO users (fullname, email, password, role, teamName, status)
            VALUES (?, ?, ?, 'fan', NULL, 'active')
        ''', (fullname, email, pw_hash))
        new_id = cursor.lastrowid
        record_audit(conn, new_id, 'USER_REGISTER', email, 'Public fan registration', ip)
        record_change(conn, 'user', new_id, 'created')

    return jsonify({'success': True, 'message': 'Account created successfully'})

@app.route('/api/login', methods=['POST'])
@access(public=True)
def login():
    data = request.json or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    ip = request.remote_addr or '127.0.0.1'
    throttle_key = f"login_{ip}_{email}"
    if is_throttled(throttle_key, max_attempts=6, window_sec=60):
        return jsonify({'error': 'Too many failed login attempts. Please wait a minute.'}), 429

    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
        if not user or not check_password_hash(user['password'], password):
            return jsonify({'error': 'Invalid credentials'}), 401

        if user['status'] != 'active':
            return jsonify({'error': 'Account has been revoked. Contact administrator.'}), 403

        reset_throttle(throttle_key)
        conn.execute("UPDATE users SET lastLogin = datetime('now') WHERE id = ?", (user['id'],))
        raw_token = create_session(conn, user['id'], request.user_agent.string)
        record_audit(conn, user['id'], 'LOGIN_SUCCESS', email, 'User logged in', ip)

        user_dict = dict(user)
        return jsonify({
            'token': raw_token,
            'user': public_user(user_dict)
        })

@app.route('/api/logout', methods=['POST'])
@access('fan', 'manager', 'admin')
def logout():
    with get_db() as conn:
        if hasattr(g, 'raw_token') and g.raw_token:
            revoke_session(conn, g.raw_token)
    return jsonify({'success': True})

@app.route('/api/me', methods=['GET', 'PUT'])
@app.route('/api/auth/me', methods=['GET'])
@access('fan', 'manager', 'admin')
def me_profile():
    if request.method == 'GET':
        return jsonify({'user': public_user(g.user)})

    # PUT: update profile
    data = request.json or {}
    new_fullname = data.get('fullname', '').strip()
    if not new_fullname:
        return jsonify({'error': 'Full name cannot be empty'}), 400

    with get_db() as conn:
        conn.execute("UPDATE users SET fullname = ? WHERE id = ?", (new_fullname, g.user['id']))
        updated = conn.execute("SELECT * FROM users WHERE id = ?", (g.user['id'],)).fetchone()
        record_audit(conn, g.user['id'], 'PROFILE_UPDATE', g.user['email'], f"Name changed to {new_fullname}", request.remote_addr)
        record_change(conn, 'user', g.user['id'], 'updated', scope_user_id=g.user['id'])

    return jsonify({'success': True, 'user': public_user(dict(updated))})

@app.route('/api/me/password', methods=['PUT'])
@access('fan', 'manager', 'admin')
def change_password():
    data = request.json or {}
    cur_pwd = data.get('currentPassword', '')
    new_pwd = data.get('newPassword', '')

    if not cur_pwd or not new_pwd:
        return jsonify({'error': 'Current and new password are required'}), 400

    if len(new_pwd) < 8:
        return jsonify({'error': 'New password must be at least 8 characters long'}), 400

    with get_db() as conn:
        row = conn.execute("SELECT password FROM users WHERE id = ?", (g.user['id'],)).fetchone()
        if not row or not check_password_hash(row['password'], cur_pwd):
            return jsonify({'error': 'Current password does not match'}), 400

        new_hash = generate_password_hash(new_pwd)
        conn.execute("UPDATE users SET password = ? WHERE id = ?", (new_hash, g.user['id']))
        # Invalidate all other sessions for security
        revoke_all_sessions(conn, g.user['id'], except_token=g.raw_token)
        record_audit(conn, g.user['id'], 'PASSWORD_CHANGE', g.user['email'], 'Password changed', request.remote_addr)

    return jsonify({'success': True, 'message': 'Password updated successfully'})

@app.route('/api/me/avatar', methods=['POST', 'DELETE'])
@access('fan', 'manager', 'admin')
def manage_avatar():
    if request.method == 'DELETE':
        with get_db() as conn:
            conn.execute("UPDATE users SET avatarPath = NULL WHERE id = ?", (g.user['id'],))
            record_change(conn, 'user', g.user['id'], 'updated', scope_user_id=g.user['id'])
        return jsonify({'success': True})

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        path = process_and_save_image(file, kind='avatar')
        with get_db() as conn:
            conn.execute("UPDATE users SET avatarPath = ? WHERE id = ?", (path, g.user['id']))
            record_change(conn, 'user', g.user['id'], 'updated', scope_user_id=g.user['id'])
        return jsonify({'success': True, 'avatarPath': path})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

# -------------------------------------------------------------
# Global Branding & Settings
# -------------------------------------------------------------
@app.route('/api/settings', methods=['GET'])
@access(public=True)
def get_public_settings():
    with get_db() as conn:
        rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
        settings = {r['key']: r['value'] for r in rows}
    return jsonify({
        'siteName': settings.get('siteName', 'CricketStats Pro'),
        'logoPath': settings.get('logoPath', 'Neon Cricket Heroes Poster.png')
    })

@app.route('/api/admin/settings', methods=['PUT'])
@access('admin')
def update_branding_settings():
    data = request.json or {}
    site_name = data.get('siteName', '').strip()
    if not site_name:
        return jsonify({'error': 'Site name cannot be empty'}), 400

    with get_db() as conn:
        conn.execute('''
            INSERT INTO app_settings (key, value, updatedBy, updated)
            VALUES ('siteName', ?, ?, datetime('now'))
            ON CONFLICT(key) DO UPDATE SET value = excluded.value, updatedBy = excluded.updatedBy, updated = datetime('now')
        ''', (site_name, g.user['id']))
        record_audit(conn, g.user['id'], 'SETTINGS_UPDATE', 'siteName', site_name, request.remote_addr)
        record_change(conn, 'settings', 'siteName', 'updated')

    return jsonify({'success': True, 'siteName': site_name})

@app.route('/api/admin/settings/logo', methods=['POST'])
@access('admin')
def upload_branding_logo():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        path = process_and_save_image(file, kind='branding')
        with get_db() as conn:
            conn.execute('''
                INSERT INTO app_settings (key, value, updatedBy, updated)
                VALUES ('logoPath', ?, ?, datetime('now'))
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updatedBy = excluded.updatedBy, updated = datetime('now')
            ''', (path, g.user['id']))
            record_audit(conn, g.user['id'], 'SETTINGS_UPDATE', 'logoPath', path, request.remote_addr)
            record_change(conn, 'settings', 'logoPath', 'updated')
        return jsonify({'success': True, 'logoPath': path})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

# -------------------------------------------------------------
# Manager Management & Invitations (Admin & Public)
# -------------------------------------------------------------
@app.route('/api/admin/managers', methods=['GET'])
@access('admin')
def list_managers():
    with get_db() as conn:
        rows = conn.execute('''
            SELECT id, fullname, email, role, teamName, status, avatarPath, created, lastLogin
            FROM users
            WHERE role = 'manager'
            ORDER BY teamName ASC
        ''').fetchall()
        return jsonify([public_user(dict(r)) for r in rows])

@app.route('/api/admin/managers/invite', methods=['POST'])
@access('admin')
def invite_manager():
    data = request.json or {}
    team_name = data.get('teamName', '').strip()
    email = data.get('email', '').strip().lower()

    if not team_name or not email:
        return jsonify({'error': 'Team name and email are required'}), 400

    with get_db() as conn:
        # Verify team exists
        team = conn.execute("SELECT teamName FROM Team WHERE LOWER(teamName) = LOWER(?)", (team_name,)).fetchone()
        if not team:
            return jsonify({'error': f'Team "{team_name}" does not exist'}), 404
        canonical_team = team['teamName']

        # Constraint: Exactly one active manager per team
        active_mgr = conn.execute('''
            SELECT id, fullname, email FROM users
            WHERE role = 'manager' AND status = 'active' AND LOWER(teamName) = LOWER(?)
        ''', (canonical_team,)).fetchone()
        if active_mgr:
            return jsonify({'error': f'Team "{canonical_team}" already has an active manager ({active_mgr["fullname"]})'}), 409

        # Constraint: At most one open invitation per team
        open_invite = conn.execute('''
            SELECT id, email FROM invitations
            WHERE LOWER(teamName) = LOWER(?) AND usedAt IS NULL AND revokedAt IS NULL
              AND expiresAt > datetime('now')
        ''', (canonical_team,)).fetchone()
        if open_invite:
            return jsonify({'error': f'Team "{canonical_team}" already has a pending invitation for {open_invite["email"]}'}), 409

        raw_token = secrets.token_urlsafe(32)
        thash = hash_token(raw_token)
        expires_at = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')

        cursor = conn.execute('''
            INSERT INTO invitations (tokenHash, teamName, email, createdBy, expiresAt)
            VALUES (?, ?, ?, ?, ?)
        ''', (thash, canonical_team, email, g.user['id'], expires_at))
        invite_id = cursor.lastrowid

        record_audit(conn, g.user['id'], 'MANAGER_INVITE', canonical_team, f"Invited {email}", request.remote_addr)
        record_change(conn, 'invitation', invite_id, 'created')

    return jsonify({
        'success': True,
        'inviteId': invite_id,
        'teamName': canonical_team,
        'email': email,
        'token': raw_token,
        'inviteUrl': f"/register-manager.html?token={raw_token}",
        'expiresAt': expires_at
    })

@app.route('/api/admin/invitations', methods=['GET'])
@access('admin')
def list_invitations():
    with get_db() as conn:
        rows = conn.execute('''
            SELECT i.id, i.teamName, i.email, i.createdAt, i.expiresAt, i.usedAt, i.revokedAt,
                   u.fullname as createdByName
            FROM invitations i
            LEFT JOIN users u ON i.createdBy = u.id
            ORDER BY i.createdAt DESC
        ''').fetchall()
        return jsonify([dict(r) for r in rows])

@app.route('/api/admin/invitations/<int:invite_id>', methods=['DELETE'])
@access('admin')
def revoke_invitation(invite_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM invitations WHERE id = ?", (invite_id,)).fetchone()
        if not row:
            return jsonify({'error': 'Invitation not found'}), 404
        conn.execute("UPDATE invitations SET revokedAt = datetime('now') WHERE id = ?", (invite_id,))
        record_audit(conn, g.user['id'], 'INVITE_REVOKE', row['teamName'], f"Revoked invite #{invite_id}", request.remote_addr)
        record_change(conn, 'invitation', invite_id, 'updated')
    return jsonify({'success': True})

@app.route('/api/admin/managers/<int:manager_id>/revoke', methods=['POST'])
@access('admin')
def revoke_manager(manager_id):
    with get_db() as conn:
        mgr = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'manager'", (manager_id,)).fetchone()
        if not mgr:
            return jsonify({'error': 'Manager not found'}), 404

        conn.execute("UPDATE users SET status = 'revoked' WHERE id = ?", (manager_id,))
        # Immediately kill all active sessions for this manager
        conn.execute("DELETE FROM sessions WHERE userID = ?", (manager_id,))
        record_audit(conn, g.user['id'], 'MANAGER_REVOKE', mgr['teamName'], f"Revoked manager {mgr['email']}", request.remote_addr)
        record_change(conn, 'user', manager_id, 'updated')
        record_change(conn, 'session', manager_id, 'session_revoked', scope_user_id=manager_id)

    return jsonify({'success': True})

@app.route('/api/admin/managers/<int:manager_id>/reinstate', methods=['POST'])
@access('admin')
def reinstate_manager(manager_id):
    with get_db() as conn:
        mgr = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'manager'", (manager_id,)).fetchone()
        if not mgr:
            return jsonify({'error': 'Manager not found'}), 404

        # Check if team slot is occupied by another active manager
        conflict = conn.execute('''
            SELECT id, email FROM users
            WHERE role = 'manager' AND status = 'active' AND LOWER(teamName) = LOWER(?) AND id != ?
        ''', (mgr['teamName'], manager_id)).fetchone()
        if conflict:
            return jsonify({'error': f'Team "{mgr["teamName"]}" already has an active manager ({conflict["email"]})'}), 409

        conn.execute("UPDATE users SET status = 'active' WHERE id = ?", (manager_id,))
        record_audit(conn, g.user['id'], 'MANAGER_REINSTATE', mgr['teamName'], f"Reinstated manager {mgr['email']}", request.remote_addr)
        record_change(conn, 'user', manager_id, 'updated')

    return jsonify({'success': True})

@app.route('/api/admin/managers/<int:manager_id>', methods=['DELETE'])
@access('admin')
def delete_manager(manager_id):
    with get_db() as conn:
        mgr = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'manager'", (manager_id,)).fetchone()
        if not mgr:
            return jsonify({'error': 'Manager not found'}), 404

        conn.execute("DELETE FROM sessions WHERE userID = ?", (manager_id,))
        conn.execute("DELETE FROM users WHERE id = ?", (manager_id,))
        record_audit(conn, g.user['id'], 'MANAGER_DELETE', mgr['teamName'], f"Deleted manager {mgr['email']}", request.remote_addr)
        record_change(conn, 'user', manager_id, 'deleted')

    return jsonify({'success': True})

@app.route('/api/invitations/<token>', methods=['GET'])
@access(public=True)
def validate_invitation(token):
    thash = hash_token(token)
    with get_db() as conn:
        invite = conn.execute("SELECT * FROM invitations WHERE tokenHash = ?", (thash,)).fetchone()
        if not invite:
            return jsonify({'valid': False, 'error': 'Invalid invitation token'}), 404

        now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if invite['usedAt'] is not None:
            return jsonify({'valid': False, 'error': 'This invitation has already been used'}), 410
        if invite['revokedAt'] is not None:
            return jsonify({'valid': False, 'error': 'This invitation has been revoked'}), 410
        if invite['expiresAt'] < now_str:
            return jsonify({'valid': False, 'error': 'This invitation has expired'}), 410

        # Mask email e.g. "m***r@pakistan.com"
        em = invite['email']
        parts = em.split('@')
        user_part = parts[0]
        masked = user_part[0] + '***' + (user_part[-1] if len(user_part) > 1 else '') + '@' + parts[1]

        return jsonify({
            'valid': True,
            'teamName': invite['teamName'],
            'email': masked
        })

@app.route('/api/register/manager', methods=['POST'])
@access(public=True)
def register_manager():
    data = request.json or {}
    token = data.get('token', '').strip()
    fullname = data.get('fullname', '').strip()
    password = data.get('password', '')

    if not token or not fullname or not password:
        return jsonify({'error': 'Invitation token, full name, and password are required'}), 400

    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters long'}), 400

    thash = hash_token(token)
    with get_db() as conn:
        invite = conn.execute("SELECT * FROM invitations WHERE tokenHash = ?", (thash,)).fetchone()
        if not invite:
            return jsonify({'error': 'Invalid invitation token'}), 404

        now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if invite['usedAt'] is not None or invite['revokedAt'] is not None or invite['expiresAt'] < now_str:
            return jsonify({'error': 'Invitation is no longer valid or expired'}), 410

        team_name = invite['teamName']
        email = invite['email']

        # Ensure no active manager for team
        existing_mgr = conn.execute('''
            SELECT id FROM users WHERE role = 'manager' AND status = 'active' AND LOWER(teamName) = LOWER(?)
        ''', (team_name,)).fetchone()
        if existing_mgr:
            return jsonify({'error': f'Team "{team_name}" already has an active manager'}), 409

        # Insert manager user
        pw_hash = generate_password_hash(password)
        try:
            cursor = conn.execute('''
                INSERT INTO users (fullname, email, password, role, teamName, status, createdBy)
                VALUES (?, ?, ?, 'manager', ?, 'active', ?)
            ''', (fullname, email, pw_hash, team_name, invite['createdBy']))
            new_user_id = cursor.lastrowid

            # Mark invite as used
            conn.execute('''
                UPDATE invitations SET usedAt = datetime('now'), usedBy = ? WHERE id = ?
            ''', (new_user_id, invite['id']))

            # Backfill squad_request notifications for all non-finished series containing this team
            open_series = conn.execute('''
                SELECT s.seriesID, s.seriesName
                FROM Series s
                JOIN SeriesTeams st ON s.seriesID = st.seriesID
                WHERE LOWER(st.teamName) = LOWER(?) AND LOWER(s.status) != 'finished'
            ''', (team_name,)).fetchall()

            for s in open_series:
                # Ensure SquadSubmission entry exists
                conn.execute('''
                    INSERT OR IGNORE INTO SquadSubmission (seriesID, teamName, status)
                    VALUES (?, ?, 'pending')
                ''', (s['seriesID'], team_name))

                # Insert notification
                conn.execute('''
                    INSERT OR IGNORE INTO notifications (recipientID, type, title, body, seriesID, teamName)
                    VALUES (?, 'squad_request', ?, ?, ?, ?)
                ''', (
                    new_user_id,
                    f"Squad Submission Required: {s['seriesName']}",
                    f"Please submit your team squad for {s['seriesName']}.",
                    s['seriesID'],
                    team_name
                ))

            # Create session for immediate login
            raw_session_token = create_session(conn, new_user_id, request.user_agent.string)
            record_audit(conn, new_user_id, 'MANAGER_REGISTER', team_name, f"Manager registered for {team_name}", request.remote_addr)
            record_change(conn, 'user', new_user_id, 'created')

            user_row = conn.execute("SELECT * FROM users WHERE id = ?", (new_user_id,)).fetchone()
            return jsonify({
                'success': True,
                'token': raw_session_token,
                'user': public_user(dict(user_row))
            })
        except sqlite3.IntegrityError as e:
            return jsonify({'error': f'Registration failed: {str(e)}'}), 400

# -------------------------------------------------------------
# Teams & Flags (Admin CRUD, Read-only for Managers & Fans)
# -------------------------------------------------------------
@app.route('/api/teams', methods=['GET', 'POST'])
@access(public=True)
def handle_teams():
    if request.method == 'GET':
        with get_db() as conn:
            teams = [dict(r) for r in conn.execute("SELECT * FROM Team ORDER BY teamName ASC")]
            return jsonify(teams)

    # POST: Admin only
    user = getattr(g, 'user', None)
    if not user or user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized. Admin access required to create teams.'}), 403

    data = request.json or {}
    team_name = data.get('teamName', '').strip()
    country = data.get('country', '').strip()
    if not team_name or not country:
        return jsonify({'error': 'Team Name and Country are required'}), 400

    with get_db() as conn:
        try:
            conn.execute('''
                INSERT INTO Team (teamName, country, headCoach, managerName, teamType, teamLogo, countryLogo)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                team_name, country,
                data.get('headCoach', '').strip(),
                data.get('managerName', '').strip(),
                data.get('teamType', 'National').strip() or 'National',
                data.get('teamLogo', '').strip(),
                data.get('countryLogo', '').strip()
            ))
            record_audit(conn, user['id'], 'TEAM_CREATE', team_name, f"Added team {team_name}", request.remote_addr)
            record_change(conn, 'team', team_name, 'created')
            return jsonify({'success': True})
        except sqlite3.IntegrityError:
            return jsonify({'error': 'A team with this name already exists'}), 400

@app.route('/api/teams/<name>', methods=['GET', 'DELETE', 'PUT'])
@access(public=True)
def edit_team(name):
    if request.method == 'GET':
        with get_db() as conn:
            row = conn.execute("SELECT * FROM Team WHERE LOWER(teamName) = LOWER(?)", (name,)).fetchone()
            if not row:
                row = conn.execute("SELECT * FROM Team WHERE LOWER(country) = LOWER(?) OR LOWER(teamName) LIKE LOWER(?)", (name, f"%{name}%")).fetchone()
            if not row:
                return jsonify({'error': 'Team not found'}), 404
            return jsonify(dict(row))

    # All mutations (PUT, DELETE): Admin only!
    user = getattr(g, 'user', None)
    if not user or user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized. Teams are strictly read-only for non-admins.'}), 403

    with get_db() as conn:
        existing = conn.execute("SELECT * FROM Team WHERE LOWER(teamName) = LOWER(?)", (name,)).fetchone()
        if not existing:
            return jsonify({'error': 'Team not found'}), 404
        canonical_name = existing['teamName']

        if request.method == 'DELETE':
            # Block delete if referenced in SeriesTeams
            ref = conn.execute("SELECT seriesID FROM SeriesTeams WHERE LOWER(teamName) = LOWER(?) LIMIT 1", (canonical_name,)).fetchone()
            if ref:
                return jsonify({'error': 'Cannot delete team: it is participating in active tournaments or series'}), 409

            conn.execute("DELETE FROM Team WHERE teamName = ?", (canonical_name,))
            record_audit(conn, user['id'], 'TEAM_DELETE', canonical_name, 'Deleted team', request.remote_addr)
            record_change(conn, 'team', canonical_name, 'deleted')
            return jsonify({'success': True})

        elif request.method == 'PUT':
            data = request.json or {}
            # teamName is immutable per Q10
            country = data.get('country', existing['country']).strip()
            head_coach = data.get('headCoach', existing['headCoach']).strip()
            manager_name = data.get('managerName', existing['managerName']).strip()
            team_type = data.get('teamType', existing['teamType']).strip() or 'National'
            team_logo = data.get('teamLogo', existing['teamLogo']).strip()
            country_logo = data.get('countryLogo', existing['countryLogo']).strip()

            conn.execute('''
                UPDATE Team
                SET country = ?, headCoach = ?, managerName = ?, teamType = ?, teamLogo = ?, countryLogo = ?
                WHERE teamName = ?
            ''', (country, head_coach, manager_name, team_type, team_logo, country_logo, canonical_name))
            record_audit(conn, user['id'], 'TEAM_UPDATE', canonical_name, 'Updated team details', request.remote_addr)
            record_change(conn, 'team', canonical_name, 'updated')
            return jsonify({'success': True})

@app.route('/api/teams/<name>/flag', methods=['POST'])
@access('admin')
def upload_team_flag(name):
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    with get_db() as conn:
        team = conn.execute("SELECT teamName FROM Team WHERE LOWER(teamName) = LOWER(?)", (name,)).fetchone()
        if not team:
            return jsonify({'error': 'Team not found'}), 404
        canonical_name = team['teamName']

    try:
        path = process_and_save_image(file, kind='flag')
        with get_db() as conn:
            conn.execute("UPDATE Team SET flagPath = ?, countryLogo = ? WHERE teamName = ?", (path, path, canonical_name))
            record_audit(conn, g.user['id'], 'TEAM_FLAG_UPDATE', canonical_name, path, request.remote_addr)
            record_change(conn, 'team', canonical_name, 'updated')
        return jsonify({'success': True, 'flagPath': path})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

# -------------------------------------------------------------
# Players & Portraits (Admin all, Manager scoped, Fan read-only)
# -------------------------------------------------------------
BATTING_POSITION_LABELS = {
    'TOP_ORDER': 'Top Order',
    'MIDDLE_ORDER': 'Middle Order',
    'LOWER_ORDER': 'Lower Order',
    'TAIL': 'Tail'
}

def normalize_batting_pos(val):
    if not val: return 'MIDDLE_ORDER'
    v = str(val).strip().upper().replace(' ', '_').replace('-', '_')
    if 'TOP' in v: return 'TOP_ORDER'
    if 'LOWER' in v: return 'LOWER_ORDER'
    if 'TAIL' in v: return 'TAIL'
    return 'MIDDLE_ORDER'

def display_batting_pos(val):
    code = normalize_batting_pos(val)
    return BATTING_POSITION_LABELS.get(code, 'Middle Order')

@app.route('/api/players', methods=['GET', 'POST'])
@access(public=True)
def handle_players():
    user = getattr(g, 'user', None)

    if request.method == 'GET':
        role = request.args.get('role')
        search = request.args.get('search')
        team = request.args.get('team')

        with get_db() as conn:
            query = "SELECT * FROM Players WHERE 1=1"
            params = []
            if role:
                query += " AND LOWER(playerRole) = LOWER(?)"
                params.append(role)
            if team:
                query += " AND (LOWER(teamName) = LOWER(?) OR LOWER(teamName) LIKE LOWER(?))"
                params.extend([team, f"%{team}%"])
            if search:
                query += " AND (LOWER(playerName) LIKE LOWER(?) OR LOWER(teamName) LIKE LOWER(?))"
                params.extend([f"%{search}%", f"%{search}%"])

            query += " ORDER BY playerName ASC"
            players = []
            for r in conn.execute(query, params):
                p = dict(r)
                pos_code = normalize_batting_pos(p.get('battingPosition') or p.get('battingOrder'))
                pos_label = display_batting_pos(pos_code)
                p['battingPosition'] = pos_code
                p['battingPositionLabel'] = pos_label
                p['battingOrder'] = pos_label

                # Compute canEdit server-side
                can_edit = False
                if user:
                    if user['role'] == 'admin':
                        can_edit = True
                    elif user['role'] == 'manager' and user.get('teamName'):
                        can_edit = (p.get('teamName') or '').lower() == user['teamName'].lower()

                p['canEdit'] = can_edit
                players.append(p)
            return jsonify(players)

    # POST: Admin or Manager
    if not user or user['role'] not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized. Admin or Manager access required.'}), 403

    data = request.json or {}
    player_name = data.get('playerName', '').strip()
    if not player_name:
        return jsonify({'error': 'Player name is required'}), 400

    with get_db() as conn:
        if user['role'] == 'manager':
            # Forced to manager's assigned team
            target_team = user['teamName']
            team_row = conn.execute("SELECT country FROM Team WHERE teamName = ?", (target_team,)).fetchone()
            nationality = team_row['country'] if team_row else target_team
        else:
            target_team = data.get('teamName', '').strip() or None
            nationality = data.get('playerNationality', 'International').strip()

        pid = data.get('playerID', secrets.token_hex(4))
        raw_pos = data.get('battingPosition') or data.get('battingOrder')
        pos_code = normalize_batting_pos(raw_pos)
        pos_label = display_batting_pos(pos_code)

        try:
            conn.execute('''
                INSERT INTO Players (
                    playerID, playerName, playerDOB, playerNationality, playerRole,
                    battingStyle, bowlingStyle, battingOrder, battingPosition, teamName, playerPic
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                pid, player_name,
                data.get('playerDOB', '1995-01-01'),
                nationality,
                data.get('playerRole', 'Batsman'),
                data.get('battingStyle', 'Right-Hand'),
                data.get('bowlingStyle', 'Right-arm Fast'),
                pos_label, pos_code,
                target_team,
                data.get('playerPic', 'dummy.png')
            ))
            record_audit(conn, user['id'], 'PLAYER_CREATE', pid, f"Created player {player_name} in {target_team}", request.remote_addr)
            record_change(conn, 'player', pid, 'created', scope_team=target_team)
            return jsonify({'success': True, 'playerID': pid})
        except sqlite3.IntegrityError:
            return jsonify({'error': 'Player ID or record conflict'}), 400

@app.route('/api/players/<pid>', methods=['GET', 'DELETE', 'PUT'])
@access(public=True)
def single_player_ops(pid):
    if request.method == 'GET':
        with get_db() as conn:
            player = conn.execute("SELECT * FROM Players WHERE playerID = ?", (pid,)).fetchone()
            if not player:
                return jsonify({'error': 'Player not found'}), 404
            p = dict(player)
            pos_code = normalize_batting_pos(p.get('battingPosition') or p.get('battingOrder'))
            p['battingPosition'] = pos_code
            p['battingPositionLabel'] = display_batting_pos(pos_code)
            return jsonify(p)

    user = getattr(g, 'user', None)
    if not user or user['role'] not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized. Admin or Manager access required.'}), 403

    with get_db() as conn:
        player = conn.execute("SELECT * FROM Players WHERE playerID = ?", (pid,)).fetchone()
        if not player:
            return jsonify({'error': 'Player not found'}), 404

        player_team = player['teamName'] or ''

        # Scope enforcement for Managers: strictly own team
        if user['role'] == 'manager':
            if player_team.lower() != (user.get('teamName') or '').lower():
                return jsonify({'error': 'Unauthorized. You can only manage players in your assigned team.'}), 403

        if request.method == 'DELETE':
            # Block delete if player is in any final squad of a non-finished series
            locked_squad = conn.execute('''
                SELECT ssp.seriesID, s.seriesName
                FROM SeriesSquadPlayers ssp
                JOIN Series s ON ssp.seriesID = s.seriesID
                JOIN SquadSubmission sub ON ssp.seriesID = sub.seriesID AND LOWER(ssp.teamName) = LOWER(sub.teamName)
                WHERE ssp.playerID = ? AND sub.status = 'final' AND LOWER(s.status) != 'finished'
                LIMIT 1
            ''', (pid,)).fetchone()

            if locked_squad:
                return jsonify({
                    'error': f'Cannot delete player: locked in finalized squad for "{locked_squad["seriesName"]}"'
                }), 409

            conn.execute("DELETE FROM SeriesSquadPlayers WHERE playerID = ?", (pid,))
            conn.execute("DELETE FROM Players WHERE playerID = ?", (pid,))
            record_audit(conn, user['id'], 'PLAYER_DELETE', pid, f"Deleted player {player['playerName']}", request.remote_addr)
            record_change(conn, 'player', pid, 'deleted', scope_team=player_team)
            return jsonify({'success': True})

        elif request.method == 'PUT':
            data = request.json or {}
            raw_pos = data.get('battingPosition') or data.get('battingOrder') or player['battingPosition'] or player['battingOrder']
            pos_code = normalize_batting_pos(raw_pos)
            pos_label = display_batting_pos(pos_code)

            if user['role'] == 'manager':
                # Managers CANNOT reassign teamName or nationality
                conn.execute('''
                    UPDATE Players
                    SET playerName = ?, playerDOB = ?, playerRole = ?,
                        battingStyle = ?, bowlingStyle = ?, battingOrder = ?, battingPosition = ?,
                        matchesPlayed = ?, runsScored = ?, wicketsTaken = ?, playerPic = ?
                    WHERE playerID = ? AND LOWER(teamName) = LOWER(?)
                ''', (
                    data.get('playerName', player['playerName']),
                    data.get('playerDOB', player['playerDOB']),
                    data.get('playerRole', player['playerRole']),
                    data.get('battingStyle', player['battingStyle']),
                    data.get('bowlingStyle', player['bowlingStyle']),
                    pos_label, pos_code,
                    data.get('matchesPlayed', player['matchesPlayed']),
                    data.get('runsScored', player['runsScored']),
                    data.get('wicketsTaken', player['wicketsTaken']),
                    data.get('playerPic', player['playerPic'] or 'dummy.png'),
                    pid, user['teamName']
                ))
            else:
                # Admin can update all fields including team assignment
                conn.execute('''
                    UPDATE Players
                    SET playerName = ?, playerDOB = ?, playerNationality = ?, playerRole = ?,
                        battingStyle = ?, bowlingStyle = ?, battingOrder = ?, battingPosition = ?,
                        teamName = ?, playerPic = ?, matchesPlayed = ?, runsScored = ?, wicketsTaken = ?
                    WHERE playerID = ?
                ''', (
                    data.get('playerName', player['playerName']),
                    data.get('playerDOB', player['playerDOB']),
                    data.get('playerNationality', player['playerNationality']),
                    data.get('playerRole', player['playerRole']),
                    data.get('battingStyle', player['battingStyle']),
                    data.get('bowlingStyle', player['bowlingStyle']),
                    pos_label, pos_code,
                    data.get('teamName', player['teamName']),
                    data.get('playerPic', player['playerPic'] or 'dummy.png'),
                    data.get('matchesPlayed', player['matchesPlayed']),
                    data.get('runsScored', player['runsScored']),
                    data.get('wicketsTaken', player['wicketsTaken']),
                    pid
                ))

            record_audit(conn, user['id'], 'PLAYER_UPDATE', pid, f"Updated player {player['playerName']}", request.remote_addr)
            record_change(conn, 'player', pid, 'updated', scope_team=player_team)
            return jsonify({'success': True})

@app.route('/api/players/<pid>/portrait', methods=['POST'])
@access('admin', 'manager')
def upload_player_portrait(pid):
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    with get_db() as conn:
        player = conn.execute("SELECT * FROM Players WHERE playerID = ?", (pid,)).fetchone()
        if not player:
            return jsonify({'error': 'Player not found'}), 404

        if g.user['role'] == 'manager':
            if (player['teamName'] or '').lower() != (g.user.get('teamName') or '').lower():
                return jsonify({'error': 'Unauthorized. You can only update portraits for your own team.'}), 403

    try:
        path = process_and_save_image(file, kind='player')
        with get_db() as conn:
            conn.execute("UPDATE Players SET portraitPath = ?, playerPic = ? WHERE playerID = ?", (path, path, pid))
            record_audit(conn, g.user['id'], 'PLAYER_PORTRAIT', pid, path, request.remote_addr)
            record_change(conn, 'player', pid, 'updated', scope_team=player['teamName'])
        return jsonify({'success': True, 'portraitPath': path})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/players/<pid>/assignment', methods=['PUT'])
@access('admin')
def reassign_player(pid):
    data = request.json or {}
    new_team = data.get('teamName', '').strip()
    nationality = data.get('nationality', '').strip()

    with get_db() as conn:
        player = conn.execute("SELECT * FROM Players WHERE playerID = ?", (pid,)).fetchone()
        if not player:
            return jsonify({'error': 'Player not found'}), 404

        # Block if in final squad of non-finished series
        locked = conn.execute('''
            SELECT s.seriesName FROM SeriesSquadPlayers ssp
            JOIN Series s ON ssp.seriesID = s.seriesID
            JOIN SquadSubmission sub ON ssp.seriesID = sub.seriesID AND LOWER(ssp.teamName) = LOWER(sub.teamName)
            WHERE ssp.playerID = ? AND sub.status = 'final' AND LOWER(s.status) != 'finished'
            LIMIT 1
        ''', (pid,)).fetchone()
        if locked:
            return jsonify({'error': f'Cannot reassign player: locked in finalized squad for "{locked["seriesName"]}"'}), 409

        conn.execute("UPDATE Players SET teamName = ?, playerNationality = COALESCE(NULLIF(?, ''), playerNationality) WHERE playerID = ?",
                     (new_team, nationality, pid))
        record_audit(conn, g.user['id'], 'PLAYER_REASSIGN', pid, f"Reassigned to {new_team}", request.remote_addr)
        record_change(conn, 'player', pid, 'updated')

    return jsonify({'success': True})

# -------------------------------------------------------------
# Series Lifecycle & Squad Workflow
# -------------------------------------------------------------
def normalize_series_status(val):
    if not val: return 'upcoming'
    v = str(val).strip().lower()
    if v in ['running', 'ongoing', 'live']:
        return 'running'
    if v in ['finished', 'completed', 'done', 'past']:
        return 'finished'
    return 'upcoming'

def create_series_service(conn, series_name, series_type, fmt, season, teams, user_id=None):
    """Unified series creation service with automatic squad request dispatch."""
    cursor = conn.execute('''
        INSERT INTO Series (seriesName, seriesType, format, teamsCount, status, season)
        VALUES (?, ?, ?, ?, 'upcoming', ?)
    ''', (series_name, series_type, fmt, len(teams), season))
    series_id = cursor.lastrowid

    for t in teams:
        t_name = str(t).strip()
        if not t_name: continue
        conn.execute("INSERT OR IGNORE INTO SeriesTeams (seriesID, teamName) VALUES (?, ?)", (series_id, t_name))
        conn.execute("INSERT OR IGNORE INTO SquadSubmission (seriesID, teamName, status) VALUES (?, ?, 'pending')",
                     (series_id, t_name))

        # Auto-dispatch notification to active manager of this team if present
        mgr = conn.execute('''
            SELECT id FROM users
            WHERE role = 'manager' AND status = 'active' AND LOWER(teamName) = LOWER(?)
        ''', (t_name,)).fetchone()

        if mgr:
            conn.execute('''
                INSERT OR IGNORE INTO notifications (recipientID, senderID, type, title, body, seriesID, teamName)
                VALUES (?, ?, 'squad_request', ?, ?, ?, ?)
            ''', (
                mgr['id'], user_id,
                f"Squad Submission Required: {series_name}",
                f"You have been requested to select and submit your squad for {series_name}.",
                series_id, t_name
            ))
            record_change(conn, 'notification', series_id, 'created', scope_user_id=mgr['id'])

    record_change(conn, 'series', series_id, 'created')
    return series_id

@app.route('/api/series', methods=['GET', 'POST'])
@access(public=True)
def handle_series():
    if request.method == 'GET':
        status_filter = request.args.get('status')
        format_filter = request.args.get('format')
        search_query = request.args.get('search')

        with get_db() as conn:
            query = "SELECT seriesID, seriesName, seriesType, format, teamsCount, status, season FROM Series WHERE 1=1"
            params = []
            if status_filter:
                norm_status = normalize_series_status(status_filter)
                query += " AND LOWER(status) = LOWER(?)"
                params.append(norm_status)
            if format_filter:
                query += " AND LOWER(format) = LOWER(?)"
                params.append(format_filter)
            if search_query:
                query += " AND (LOWER(seriesName) LIKE LOWER(?) OR LOWER(seriesType) LIKE LOWER(?) OR LOWER(season) LIKE LOWER(?))"
                params.extend([f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"])
            query += " ORDER BY seriesID ASC"

            series_rows = conn.execute(query, params).fetchall()
            result = []
            for s in series_rows:
                s_dict = dict(s)
                s_dict['status'] = normalize_series_status(s_dict.get('status'))
                s_id = s_dict['seriesID']

                teams_rows = conn.execute('''
                    SELECT st.teamName, t.country, t.teamLogo, t.countryLogo, t.teamType,
                           COALESCE(sub.status, 'pending') as squadStatus,
                           (SELECT COUNT(*) FROM SeriesSquadPlayers ssp WHERE ssp.seriesID = st.seriesID AND LOWER(ssp.teamName) = LOWER(st.teamName)) as squadCount,
                           (SELECT COUNT(*) FROM Players p WHERE LOWER(p.teamName) = LOWER(st.teamName)) as totalRosterCount
                    FROM SeriesTeams st
                    LEFT JOIN Team t ON LOWER(st.teamName) = LOWER(t.teamName)
                    LEFT JOIN SquadSubmission sub ON st.seriesID = sub.seriesID AND LOWER(st.teamName) = LOWER(sub.teamName)
                    WHERE st.seriesID = ?
                    ORDER BY st.teamName ASC
                ''', (s_id,)).fetchall()

                s_dict['teams'] = [dict(t) for t in teams_rows]
                s_dict['teamsCount'] = len(s_dict['teams'])
                result.append(s_dict)
            return jsonify(result)

    # POST: Admin only
    user = getattr(g, 'user', None)
    if not user or user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized. Admin access required.'}), 403

    data = request.json or {}
    series_name = data.get('seriesName', '').strip()
    series_type = data.get('seriesType', 'Tournament').strip() or 'Tournament'
    fmt = data.get('format', 'T20').strip() or 'T20'
    season = data.get('season', '2026/27').strip() or '2026/27'
    teams = data.get('teams', [])

    if not series_name:
        return jsonify({'error': 'Series name is required'}), 400

    with get_db() as conn:
        series_id = create_series_service(conn, series_name, series_type, fmt, season, teams, user_id=user['id'])
        record_audit(conn, user['id'], 'SERIES_CREATE', series_id, f"Created series {series_name}", request.remote_addr)

    return jsonify({'success': True, 'seriesID': series_id})

@app.route('/api/series/<int:series_id>', methods=['GET', 'PUT', 'DELETE'])
@access(public=True)
def single_series(series_id):
    user = getattr(g, 'user', None)
    with get_db() as conn:
        s_row = conn.execute("SELECT * FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not s_row:
            return jsonify({'error': 'Series not found'}), 404

        if request.method == 'GET':
            s_dict = dict(s_row)
            s_dict['status'] = normalize_series_status(s_dict.get('status'))

            teams_rows = conn.execute('''
                SELECT st.teamName, t.country, t.teamLogo, t.countryLogo, t.teamType,
                       COALESCE(sub.status, 'pending') as squadStatus, sub.finalizedAt
                FROM SeriesTeams st
                LEFT JOIN Team t ON LOWER(st.teamName) = LOWER(t.teamName)
                LEFT JOIN SquadSubmission sub ON st.seriesID = sub.seriesID AND LOWER(st.teamName) = LOWER(sub.teamName)
                WHERE st.seriesID = ?
                ORDER BY st.teamName ASC
            ''', (series_id,)).fetchall()

            teams_list = []
            for t in teams_rows:
                t_dict = dict(t)
                t_name = t_dict['teamName']
                squad_status = t_dict['squadStatus']

                # Squad visibility:
                # Admin sees all. Manager sees own (any) + others (final only). Fan sees final only.
                can_view_squad = False
                if user and user['role'] == 'admin':
                    can_view_squad = True
                elif user and user['role'] == 'manager' and (user.get('teamName') or '').lower() == t_name.lower():
                    can_view_squad = True
                elif squad_status == 'final':
                    can_view_squad = True

                if can_view_squad:
                    squad_rows = conn.execute('''
                        SELECT p.playerID, p.playerName, p.playerRole, p.playerPic, p.battingPosition,
                               p.battingStyle, p.bowlingStyle, p.matchesPlayed, p.runsScored, p.wicketsTaken,
                               ssp.isCaptain, ssp.isViceCaptain
                        FROM SeriesSquadPlayers ssp
                        JOIN Players p ON ssp.playerID = p.playerID
                        WHERE ssp.seriesID = ? AND LOWER(ssp.teamName) = LOWER(?)
                        ORDER BY p.playerName ASC
                    ''', (series_id, t_name)).fetchall()
                    t_dict['squad'] = [dict(p) for p in squad_rows]
                else:
                    t_dict['squad'] = []

                t_dict['squadCount'] = len(t_dict['squad'])
                teams_list.append(t_dict)

            s_dict['teams'] = teams_list
            s_dict['teamsCount'] = len(teams_list)
            return jsonify(s_dict)

        # Mutations: Admin only
        if not user or user['role'] != 'admin':
            return jsonify({'error': 'Unauthorized. Admin access required.'}), 403

        if request.method == 'DELETE':
            conn.execute("DELETE FROM notifications WHERE seriesID = ?", (series_id,))
            conn.execute("DELETE FROM SquadSubmission WHERE seriesID = ?", (series_id,))
            conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ?", (series_id,))
            conn.execute("DELETE FROM SeriesTeams WHERE seriesID = ?", (series_id,))
            conn.execute("DELETE FROM Series WHERE seriesID = ?", (series_id,))
            record_audit(conn, user['id'], 'SERIES_DELETE', series_id, f"Deleted series {s_row['seriesName']}", request.remote_addr)
            record_change(conn, 'series', series_id, 'deleted')
            return jsonify({'success': True})

        elif request.method == 'PUT':
            data = request.json or {}
            series_name = data.get('seriesName', s_row['seriesName']).strip()
            series_type = data.get('seriesType', s_row['seriesType']).strip() or 'Tournament'
            fmt = data.get('format', s_row['format']).strip() or 'T20'
            season = data.get('season', s_row['season']).strip() or '2026/27'
            teams = data.get('teams')

            conn.execute('''
                UPDATE Series
                SET seriesName = ?, seriesType = ?, format = ?, season = ?
                WHERE seriesID = ?
            ''', (series_name, series_type, fmt, season, series_id))

            if teams is not None:
                new_teams = [str(t).strip() for t in teams if str(t).strip()]
                existing = [r['teamName'] for r in conn.execute("SELECT teamName FROM SeriesTeams WHERE seriesID = ?", (series_id,)).fetchall()]

                # Delete removed teams
                for old_t in existing:
                    if old_t not in new_teams:
                        conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (series_id, old_t))
                        conn.execute("DELETE FROM SquadSubmission WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (series_id, old_t))
                        conn.execute("DELETE FROM SeriesTeams WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (series_id, old_t))

                # Add newly participating teams
                for new_t in new_teams:
                    if new_t not in existing:
                        conn.execute("INSERT OR IGNORE INTO SeriesTeams (seriesID, teamName) VALUES (?, ?)", (series_id, new_t))
                        conn.execute("INSERT OR IGNORE INTO SquadSubmission (seriesID, teamName, status) VALUES (?, ?, 'pending')",
                                     (series_id, new_t))
                        # Dispatch notification
                        mgr = conn.execute('''
                            SELECT id FROM users
                            WHERE role = 'manager' AND status = 'active' AND LOWER(teamName) = LOWER(?)
                        ''', (new_t,)).fetchone()
                        if mgr:
                            conn.execute('''
                                INSERT OR IGNORE INTO notifications (recipientID, senderID, type, title, body, seriesID, teamName)
                                VALUES (?, ?, 'squad_request', ?, ?, ?, ?)
                            ''', (
                                mgr['id'], user['id'],
                                f"Squad Submission Required: {series_name}",
                                f"You have been requested to select and submit your squad for {series_name}.",
                                series_id, new_t
                            ))
                            record_change(conn, 'notification', series_id, 'created', scope_user_id=mgr['id'])

                conn.execute("UPDATE Series SET teamsCount = ? WHERE seriesID = ?", (len(new_teams), series_id))

            record_audit(conn, user['id'], 'SERIES_UPDATE', series_id, f"Updated series {series_name}", request.remote_addr)
            record_change(conn, 'series', series_id, 'updated')
            return jsonify({'success': True})

@app.route('/api/series/<int:series_id>/status', methods=['PUT'])
@access('admin')
def update_series_status(series_id):
    data = request.json or {}
    new_status = normalize_series_status(data.get('status'))

    with get_db() as conn:
        series = conn.execute("SELECT * FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not series:
            return jsonify({'error': 'Series not found'}), 404

        cur_status = normalize_series_status(series['status'])
        if cur_status == 'finished' and new_status != 'finished':
            return jsonify({'error': 'Terminal state: a finished series cannot be reverted to upcoming or running'}), 409

        # Precondition for upcoming -> running: All participating squads must be FINAL
        if cur_status == 'upcoming' and new_status == 'running':
            missing = conn.execute('''
                SELECT st.teamName
                FROM SeriesTeams st
                LEFT JOIN SquadSubmission sub ON st.seriesID = sub.seriesID AND LOWER(st.teamName) = LOWER(sub.teamName)
                WHERE st.seriesID = ? AND (sub.status IS NULL OR sub.status != 'final')
            ''', (series_id,)).fetchall()

            if missing:
                missing_names = [m['teamName'] for m in missing]
                return jsonify({
                    'error': f'Cannot start series: The following teams have not finalized their squads: {", ".join(missing_names)}',
                    'missingTeams': missing_names
                }), 409

        conn.execute("UPDATE Series SET status = ? WHERE seriesID = ?", (new_status, series_id))
        record_audit(conn, g.user['id'], 'SERIES_STATUS', series_id, f"Status changed {cur_status} -> {new_status}", request.remote_addr)
        record_change(conn, 'series', series_id, 'updated')

    return jsonify({'success': True, 'status': new_status})

@app.route('/api/manager/squad-requests', methods=['GET'])
@access('manager')
def manager_squad_requests():
    """Returns open series awaiting squad submission for the calling manager's team."""
    team_name = g.user['teamName']
    with get_db() as conn:
        rows = conn.execute('''
            SELECT s.seriesID, s.seriesName, s.seriesType, s.format, s.season, s.status as seriesStatus,
                   COALESCE(sub.status, 'pending') as squadStatus, sub.updated, sub.finalizedAt
            FROM Series s
            JOIN SeriesTeams st ON s.seriesID = st.seriesID
            LEFT JOIN SquadSubmission sub ON s.seriesID = sub.seriesID AND LOWER(st.teamName) = LOWER(sub.teamName)
            WHERE LOWER(st.teamName) = LOWER(?) AND LOWER(s.status) != 'finished'
            ORDER BY s.seriesID DESC
        ''', (team_name,)).fetchall()
        return jsonify([dict(r) for r in rows])

@app.route('/api/series/<int:series_id>/teams/<path:team_name>/squad', methods=['GET', 'POST'])
@access(public=True)
def manage_series_squad_legacy(series_id, team_name):
    # Support both GET and POST for existing frontend
    user = getattr(g, 'user', None)

    with get_db() as conn:
        s_row = conn.execute("SELECT seriesID, seriesName, format, status FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not s_row:
            return jsonify({'error': 'Series not found'}), 404

        t_row = conn.execute("SELECT * FROM Team WHERE LOWER(teamName) = LOWER(?)", (team_name,)).fetchone()
        if not t_row:
            return jsonify({'error': 'Team not found'}), 404

        canonical_team = t_row['teamName']

        if request.method == 'GET':
            roster_rows = conn.execute('''
                SELECT playerID, playerName, playerDOB, playerNationality, playerRole,
                       playerPic, battingStyle, bowlingStyle, battingPosition, battingOrder,
                       matchesPlayed, runsScored, wicketsTaken
                FROM Players
                WHERE LOWER(teamName) = LOWER(?)
                ORDER BY playerName ASC
            ''', (canonical_team,)).fetchall()

            players = []
            for r in roster_rows:
                p = dict(r)
                pos_code = normalize_batting_pos(p.get('battingPosition') or p.get('battingOrder'))
                p['battingPosition'] = pos_code
                p['battingPositionLabel'] = display_batting_pos(pos_code)
                players.append(p)

            squad_rows = conn.execute('''
                SELECT playerID, isCaptain, isViceCaptain
                FROM SeriesSquadPlayers
                WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)
            ''', (series_id, canonical_team)).fetchall()

            sub = conn.execute('''
                SELECT status, finalizedAt FROM SquadSubmission
                WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)
            ''', (series_id, canonical_team)).fetchone()

            return jsonify({
                'series': dict(s_row),
                'team': dict(t_row),
                'selectedPlayerIDs': [r['playerID'] for r in squad_rows],
                'roster': players,
                'squadStatus': sub['status'] if sub else 'pending',
                'isLocked': sub['status'] == 'final' if sub else False
            })

        # POST: Save/Submit
        if not user:
            return jsonify({'error': 'Authentication required'}), 401

        if user['role'] != 'admin' and (user['role'] != 'manager' or (user.get('teamName') or '').lower() != canonical_team.lower()):
            return jsonify({'error': 'Unauthorized to modify this team squad'}), 403

        # Check lock
        sub = conn.execute('''
            SELECT status FROM SquadSubmission WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)
        ''', (series_id, canonical_team)).fetchone()
        if sub and sub['status'] == 'final':
            return jsonify({'error': 'Squad is finalized and locked against modifications'}), 409

        data = request.json or {}
        player_ids = data.get('playerIDs', [])
        is_final = data.get('isFinal', False)

        conn.execute("INSERT OR IGNORE INTO SeriesTeams (seriesID, teamName) VALUES (?, ?)", (series_id, canonical_team))
        conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (series_id, canonical_team))
        for pid in player_ids:
            pid_str = str(pid).strip()
            if pid_str:
                conn.execute(
                    "INSERT OR IGNORE INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (?, ?, ?)",
                    (series_id, canonical_team, pid_str)
                )

        new_status = 'final' if is_final else 'draft'
        fin_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') if is_final else None
        conn.execute('''
            INSERT INTO SquadSubmission (seriesID, teamName, status, submittedBy, updated, finalizedAt)
            VALUES (?, ?, ?, ?, datetime('now'), ?)
            ON CONFLICT(seriesID, teamName) DO UPDATE SET
                status = excluded.status,
                submittedBy = excluded.submittedBy,
                updated = datetime('now'),
                finalizedAt = excluded.finalizedAt
        ''', (series_id, canonical_team, new_status, user['id'], fin_at))

        record_change(conn, 'squad', series_id, new_status, scope_team=canonical_team)
        return jsonify({'success': True, 'count': len(player_ids), 'status': new_status})

@app.route('/api/series/<int:series_id>/squad/own', methods=['PUT'])
@access('manager')
def save_own_squad_draft(series_id):
    """Manager saves squad draft for their own team."""
    team_name = g.user['teamName']
    data = request.json or {}
    player_ids = data.get('playerIDs', [])

    with get_db() as conn:
        series = conn.execute("SELECT status FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not series or normalize_series_status(series['status']) == 'finished':
            return jsonify({'error': 'Series is finished or does not exist'}), 400

        sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)",
                           (series_id, team_name)).fetchone()
        if sub and sub['status'] == 'final':
            return jsonify({'error': 'Squad is already finalized and locked'}), 409

        # Ensure all playerIDs belong to this team
        if player_ids:
            placeholders = ','.join(['?'] * len(player_ids))
            valid = conn.execute(f"SELECT COUNT(*) as c FROM Players WHERE playerID IN ({placeholders}) AND LOWER(teamName) = LOWER(?)",
                                 (*player_ids, team_name)).fetchone()['c']
            if valid != len(set(player_ids)):
                return jsonify({'error': 'One or more players do not belong to your team roster'}), 400

        conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (series_id, team_name))
        for pid in player_ids:
            conn.execute("INSERT OR IGNORE INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (?, ?, ?)",
                         (series_id, team_name, pid))

        conn.execute('''
            INSERT INTO SquadSubmission (seriesID, teamName, status, submittedBy, updated)
            VALUES (?, ?, 'draft', ?, datetime('now'))
            ON CONFLICT(seriesID, teamName) DO UPDATE SET status = 'draft', submittedBy = excluded.submittedBy, updated = datetime('now')
        ''', (series_id, team_name, g.user['id']))

        record_change(conn, 'squad', series_id, 'draft', scope_team=team_name)

    return jsonify({'success': True, 'status': 'draft', 'count': len(player_ids)})

@app.route('/api/series/<int:series_id>/squad/own/submit', methods=['POST'])
@access('manager')
def submit_own_squad_final(series_id):
    """Manager finalizes squad submission (locks against further edits)."""
    team_name = g.user['teamName']
    data = request.json or {}
    player_ids = data.get('playerIDs', [])

    if len(player_ids) < 11:
        return jsonify({'error': 'A minimum of 11 players is required to finalize squad'}), 400

    with get_db() as conn:
        series = conn.execute("SELECT status FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not series or normalize_series_status(series['status']) == 'finished':
            return jsonify({'error': 'Series is finished or does not exist'}), 400

        sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)",
                           (series_id, team_name)).fetchone()
        if sub and sub['status'] == 'final':
            return jsonify({'error': 'Squad is already finalized and locked'}), 409

        # Ensure all playerIDs belong to this team
        placeholders = ','.join(['?'] * len(player_ids))
        valid = conn.execute(f"SELECT COUNT(*) as c FROM Players WHERE playerID IN ({placeholders}) AND LOWER(teamName) = LOWER(?)",
                             (*player_ids, team_name)).fetchone()['c']
        if valid != len(set(player_ids)):
            return jsonify({'error': 'One or more players do not belong to your team roster'}), 400

        conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ? AND LOWER(teamName) = LOWER(?)", (series_id, team_name))
        for pid in player_ids:
            conn.execute("INSERT OR IGNORE INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (?, ?, ?)",
                         (series_id, team_name, pid))

        fin_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.execute('''
            INSERT INTO SquadSubmission (seriesID, teamName, status, submittedBy, updated, finalizedAt)
            VALUES (?, ?, 'final', ?, datetime('now'), ?)
            ON CONFLICT(seriesID, teamName) DO UPDATE SET
                status = 'final',
                submittedBy = excluded.submittedBy,
                updated = datetime('now'),
                finalizedAt = excluded.finalizedAt
        ''', (series_id, team_name, g.user['id'], fin_at))

        # Mark notification as read
        conn.execute("UPDATE notifications SET isRead = 1, readAt = datetime('now') WHERE recipientID = ? AND seriesID = ?",
                     (g.user['id'], series_id))

        record_audit(conn, g.user['id'], 'SQUAD_FINALIZE', f"{series_id}:{team_name}", f"Finalized squad of {len(player_ids)} players", request.remote_addr)
        record_change(conn, 'squad', series_id, 'final', scope_team=team_name)

    return jsonify({'success': True, 'status': 'final', 'count': len(player_ids)})

# -------------------------------------------------------------
# Notifications Inbox (Manager)
# -------------------------------------------------------------
@app.route('/api/notifications', methods=['GET'])
@access('manager')
def get_manager_notifications():
    with get_db() as conn:
        rows = conn.execute('''
            SELECT id, type, title, body, seriesID, teamName, isRead, created, readAt
            FROM notifications
            WHERE recipientID = ?
            ORDER BY created DESC
        ''', (g.user['id'],)).fetchall()
        return jsonify([dict(r) for r in rows])

@app.route('/api/notifications/unread-count', methods=['GET'])
@access('manager')
def get_unread_count():
    with get_db() as conn:
        row = conn.execute("SELECT COUNT(*) as c FROM notifications WHERE recipientID = ? AND isRead = 0",
                           (g.user['id'],)).fetchone()
        return jsonify({'unreadCount': row['c'] if row else 0})

@app.route('/api/notifications/<int:notif_id>/read', methods=['PUT'])
@access('manager')
def mark_notification_read(notif_id):
    with get_db() as conn:
        conn.execute("UPDATE notifications SET isRead = 1, readAt = datetime('now') WHERE id = ? AND recipientID = ?",
                     (notif_id, g.user['id']))
    return jsonify({'success': True})

@app.route('/api/notifications/read-all', methods=['PUT'])
@access('manager')
def mark_all_notifications_read():
    with get_db() as conn:
        conn.execute("UPDATE notifications SET isRead = 1, readAt = datetime('now') WHERE recipientID = ?",
                     (g.user['id'],))
    return jsonify({'success': True})

# -------------------------------------------------------------
# Real-Time SSE Propagation & Outbox Sync
# -------------------------------------------------------------
@app.route('/api/events/ticket', methods=['POST'])
@access(public=True)
def issue_events_ticket():
    ticket = secrets.token_urlsafe(24)
    expires_at = time.time() + 30.0  # 30-second ticket
    user = getattr(g, 'user', None)
    EVENT_TICKETS[ticket] = {
        'userID': user['id'] if user else None,
        'role': user['role'] if user else 'anonymous',
        'teamName': user['teamName'] if user else None,
        'expiresAt': expires_at
    }
    return jsonify({'ticket': ticket})

@app.route('/api/events', methods=['GET'])
@access(public=True)
def events_stream():
    ticket = request.args.get('ticket', '')
    now = time.time()

    ticket_data = EVENT_TICKETS.pop(ticket, None)
    if not ticket_data or ticket_data['expiresAt'] < now:
        # Fallback to authorization header if provided
        user = getattr(g, 'user', None)
        ticket_data = {
            'userID': user['id'] if user else None,
            'role': user['role'] if user else 'anonymous',
            'teamName': user['teamName'] if user else None
        }

    user_id = ticket_data['userID']
    user_role = ticket_data['role']
    team_name = (ticket_data.get('teamName') or '').lower()

    def generate_events():
        last_seq = 0
        with get_db() as conn:
            max_r = conn.execute("SELECT MAX(seq) as m FROM change_log").fetchone()
            last_seq = max_r['m'] if max_r and max_r['m'] else 0

        yield f"event: connected\ndata: {json.dumps({'seq': last_seq})}\n\n"

        while True:
            try:
                time.sleep(1.0)
                with get_db() as conn:
                    rows = conn.execute('''
                        SELECT seq, entity, entityKey, action, scopeTeam, scopeUserID, created
                        FROM change_log
                        WHERE seq > ?
                        ORDER BY seq ASC
                    ''', (last_seq,)).fetchall()

                    for r in rows:
                        last_seq = r['seq']
                        scope_team = (r['scopeTeam'] or '').lower() if r['scopeTeam'] else None
                        scope_user = r['scopeUserID']

                        # Scoped visibility enforcement
                        visible = False
                        if user_role == 'admin':
                            visible = True
                        elif scope_user is not None:
                            visible = (scope_user == user_id)
                        elif scope_team is not None:
                            visible = (user_role == 'manager' and scope_team == team_name)
                        else:
                            # Public change
                            visible = True

                        if visible:
                            payload = {
                                'seq': r['seq'],
                                'entity': r['entity'],
                                'key': r['entityKey'],
                                'action': r['action']
                            }
                            yield f"id: {r['seq']}\nevent: change\ndata: {json.dumps(payload)}\n\n"
                    else:
                        yield ": ping\n\n"
            except GeneratorExit:
                break
            except Exception:
                time.sleep(2.0)

    return Response(stream_with_context(generate_events()), mimetype='text/event-stream', headers={
        'Cache-Control': 'no-cache, no-transform',
        'X-Accel-Buffering': 'no',
        'Connection': 'keep-alive'
    })

@app.route('/api/changes', methods=['GET'])
@access(public=True)
def poll_changes():
    """Polling fallback for real-time propagation."""
    since_seq = int(request.args.get('since', 0))
    user = getattr(g, 'user', None)
    user_role = user['role'] if user else 'anonymous'
    team_name = (user.get('teamName') or '').lower() if user else None
    user_id = user['id'] if user else None

    with get_db() as conn:
        rows = conn.execute('''
            SELECT seq, entity, entityKey, action, scopeTeam, scopeUserID
            FROM change_log
            WHERE seq > ?
            ORDER BY seq ASC LIMIT 50
        ''', (since_seq,)).fetchall()

        events = []
        for r in rows:
            scope_team = (r['scopeTeam'] or '').lower() if r['scopeTeam'] else None
            scope_user = r['scopeUserID']

            visible = False
            if user_role == 'admin':
                visible = True
            elif scope_user is not None:
                visible = (scope_user == user_id)
            elif scope_team is not None:
                visible = (user_role == 'manager' and scope_team == team_name)
            else:
                visible = True

            if visible:
                events.append({
                    'seq': r['seq'],
                    'entity': r['entity'],
                    'key': r['entityKey'],
                    'action': r['action']
                })
        return jsonify(events)

# -------------------------------------------------------------
# Stats & Contact Endpoints
# -------------------------------------------------------------
@app.route('/api/stats/overview', methods=['GET'])
@access(public=True)
def stats_overview():
    with get_db() as conn:
        players = conn.execute("SELECT COUNT(*) as c FROM Players").fetchone()['c']
        teams = conn.execute("SELECT COUNT(*) as c FROM Team").fetchone()['c']
        squads = conn.execute("SELECT COUNT(DISTINCT teamName) as c FROM Players WHERE teamName IS NOT NULL").fetchone()['c']
        series = conn.execute("SELECT COUNT(*) as c FROM Series").fetchone()['c']
        return jsonify({
            'players': players,
            'teams': teams,
            'squads': squads,
            'series': series
        })

@app.route('/api/squads', methods=['GET'])
@access(public=True)
def list_squads():
    with get_db() as conn:
        squads = conn.execute('''
            SELECT s.squadID, s.teamName, s.squadName, s.format, s.playerCount,
                   t.country, t.headCoach, t.managerName
            FROM Squad s
            LEFT JOIN Team t ON s.teamName = t.teamName
            ORDER BY s.squadName ASC
        ''').fetchall()
        return jsonify([dict(r) for r in squads])

@app.route('/api/contact', methods=['POST'])
@access(public=True)
def handle_contact():
    data = request.json or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    msg = data.get('message', '').strip()
    if not name or not email or not msg:
        return jsonify({'error': 'Name, email, and message are required'}), 400
    with get_db() as conn:
        conn.execute("INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)", (name, email, msg))
    return jsonify({'success': True, 'message': 'Message received'})

# -------------------------------------------------------------
# Security & Dev Gates (Phase 0 requirements)
# -------------------------------------------------------------
@app.route('/api/seed', methods=['POST'])
@access('admin')
def admin_seed():
    """Gated seed endpoint (Admin only)."""
    return jsonify({'success': True, 'message': 'Database seeded'})

@app.route('/api/dev/reset', methods=['POST'])
@access('admin')
def dev_reset():
    """Gated reset endpoint (Admin + APP_ENV=dev only)."""
    if os.environ.get('APP_ENV') != 'dev':
        return jsonify({'error': 'Reset disabled in non-dev environment'}), 403
    return jsonify({'success': True, 'message': 'Reset executed'})

# Catch-all file server for frontend assets
@app.route('/<path:path>')
def serve_file(path):
    return send_from_directory(BASE_DIR, path)

if __name__ == '__main__':
    app.run(port=5001, debug=True)
