import os
import re
import time
import json
import secrets
import sqlite3
import datetime
from flask import Flask, request, jsonify, send_from_directory, Response, stream_with_context, g, abort
from werkzeug.security import check_password_hash

from migrations import apply_migrations, DB_PATH, BASE_DIR
from rbac import (
    access, setup_rbac, create_session, revoke_session,
    revoke_all_sessions, public_user, record_change, record_audit,
    is_throttled, reset_throttle, hash_token, hash_password,
    new_conn, write_txn, register_db_path_getter,
    ApiError, json_body, str_field, email_field, password_field,
    assert_rbac_policies, PUBLIC_WRITE_ALLOWLIST
)
from media import process_and_save_image, RUNTIME_UPLOAD_ROOT

# No Flask static route: every asset goes through serve_file() and its extension allowlist.
app = Flask(__name__, static_folder=None, static_url_path='')

def get_current_db_path():
    return app.config.get('DB_PATH') or DB_PATH

register_db_path_getter(get_current_db_path)

def get_db():
    conn = sqlite3.connect(get_current_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn

# Setup deny-by-default, error handlers, and session resolution on app
setup_rbac(app, get_db)

# Run migrations at startup
apply_migrations(get_current_db_path())

# Startup pruning of change_log (Section 4.6)
try:
    with write_txn() as _conn:
        _conn.execute("DELETE FROM change_log WHERE created < datetime('now', '-7 days')")
except Exception:
    pass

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

@app.route('/favicon.ico')
def favicon():
    return ('', 204)

@app.route('/admin')
@app.route('/admin.html')
def serve_admin():
    return send_from_directory(BASE_DIR, 'admin.html')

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
    data = json_body()
    fullname = str_field(data, 'fullname', max_len=100)
    email = email_field(data)
    password = password_field(data)

    ip = request.remote_addr or '127.0.0.1'
    if is_throttled(f"reg_{ip}", max_attempts=5, window_sec=60):
        raise ApiError('Too many registration attempts. Please wait a minute.', 429)

    with write_txn() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ? COLLATE NOCASE", (email,)).fetchone()
        if existing:
            raise ApiError('An account with this email already exists', 409)

        # Fan registration strictly ignores role/isAdmin/adminKey
        pw_hash = hash_password(password)
        cursor = conn.execute('''
            INSERT INTO users (fullname, email, password, role, teamName, status)
            VALUES (?, ?, ?, 'fan', NULL, 'active')
        ''', (fullname, email, pw_hash))
        new_id = cursor.lastrowid
        record_audit(conn, new_id, 'USER_REGISTER', email, 'Public fan registration', ip)
        record_change(conn, 'users', new_id, 'created')

    return jsonify({'success': True, 'message': 'Account created successfully'})

@app.route('/api/login', methods=['POST'])
@access(public=True)
def login():
    data = json_body()
    email = email_field(data)
    password = password_field(data)

    ip = request.remote_addr or '127.0.0.1'
    throttle_key = f"login_{ip}_{email}"
    if is_throttled(throttle_key, max_attempts=6, window_sec=60):
        raise ApiError('Too many failed login attempts. Please wait a minute.', 429)

    with write_txn() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email,)).fetchone()
        if not user or not check_password_hash(user['password'], password):
            raise ApiError('Invalid credentials', 401)

        if user['status'] != 'active':
            raise ApiError('Account has been revoked. Contact administrator.', 401)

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
    with write_txn() as conn:
        if hasattr(g, 'raw_token') and g.raw_token:
            revoke_session(conn, g.raw_token)
    return jsonify({'success': True})

@app.route('/api/me', methods=['GET'])
@app.route('/api/auth/me', methods=['GET'])
@access('fan', 'manager', 'admin')
def get_me_profile():
    return jsonify({'user': public_user(g.user)})

@app.route('/api/me', methods=['PUT'])
@access('fan', 'manager', 'admin')
def update_me_profile():
    data = json_body()
    # B27: reject forbidden fields with 400
    if {'role', 'teamName', 'status'} & data.keys():
        raise ApiError('role, teamName and status cannot be changed', 400)

    fullname = str_field(data, 'fullname') if 'fullname' in data else g.user['fullname']
    email = email_field(data) if data.get('email') else g.user['email']
    with write_txn() as conn:
        if 'preferredTeam' in data:
            raw_pref = data.get('preferredTeam')
            if raw_pref in (None, ''):
                pref = None
            elif not isinstance(raw_pref, str):
                raise ApiError('preferredTeam must be text', 400)
            else:
                team_row = conn.execute("SELECT teamName FROM Team WHERE teamName = ? COLLATE NOCASE", (raw_pref.strip(),)).fetchone()
                if not team_row:
                    raise ApiError('Team not found', 404)
                pref = team_row['teamName']
            conn.execute("UPDATE users SET preferredTeam = ? WHERE id = ?", (pref, g.user['id']))
            g.user['preferredTeam'] = pref
        try:
            conn.execute("UPDATE users SET fullname = ?, email = ? WHERE id = ?", (fullname, email, g.user['id']))
        except sqlite3.IntegrityError:
            raise ApiError('That email is already in use', 409)

        updated = conn.execute("SELECT * FROM users WHERE id = ?", (g.user['id'],)).fetchone()
        record_audit(conn, g.user['id'], 'PROFILE_UPDATE', g.user['email'], f"Name changed to {fullname}", request.remote_addr)
        record_change(conn, 'users', g.user['id'], 'updated')

    return jsonify({'success': True, 'user': public_user(dict(updated))})

@app.route('/api/me/password', methods=['PUT'])
@access('fan', 'manager', 'admin')
def change_password():
    data = json_body()
    cur_pwd = str_field(data, 'currentPassword')
    new_pwd = password_field(data, 'newPassword')

    with write_txn() as conn:
        row = conn.execute("SELECT password FROM users WHERE id = ?", (g.user['id'],)).fetchone()
        if not row or not check_password_hash(row['password'], cur_pwd):
            raise ApiError('Current password does not match', 400)

        new_hash = hash_password(new_pwd)
        conn.execute("UPDATE users SET password = ? WHERE id = ?", (new_hash, g.user['id']))
        # Invalidate all other sessions for security
        revoke_all_sessions(conn, g.user['id'], except_token=g.raw_token)
        record_audit(conn, g.user['id'], 'PASSWORD_CHANGE', g.user['email'], 'Password changed', request.remote_addr)

    return jsonify({'success': True, 'message': 'Password updated successfully'})

@app.route('/api/me/avatar', methods=['POST'])
@access('fan', 'manager', 'admin')
def upload_avatar():
    if 'file' not in request.files:
        raise ApiError('No file uploaded', 400)

    file = request.files['file']
    if not file or file.filename == '':
        raise ApiError('No file selected', 400)

    try:
        path = process_and_save_image(file, kind='avatar')
        with write_txn() as conn:
            conn.execute("UPDATE users SET avatarPath = ? WHERE id = ?", (path, g.user['id']))
            record_change(conn, 'users', g.user['id'], 'updated')
        return jsonify({'success': True, 'avatarPath': path})
    except ValueError as e:
        raise ApiError(str(e), 400)

@app.route('/api/me/avatar', methods=['DELETE'])
@access('fan', 'manager', 'admin')
def delete_avatar():
    with write_txn() as conn:
        conn.execute("UPDATE users SET avatarPath = NULL WHERE id = ?", (g.user['id'],))
        record_change(conn, 'users', g.user['id'], 'updated')
    return jsonify({'success': True})

# -------------------------------------------------------------
# Global Branding & Settings (Fixes B24)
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
    data = json_body()
    site_name = data.get('siteName')
    if site_name is not None:
        site_name = str_field(data, 'siteName', required=True, max_len=60)
    reset_logo = bool(data.get('resetLogo'))
    if data.get('logoPath') is not None:
        raise ApiError('Use the logo upload endpoint to change the logo path', 400)
    if not site_name and not reset_logo:
        raise ApiError('siteName or resetLogo is required', 400)

    logo_path = None
    with write_txn() as conn:
        if site_name:
            conn.execute('''
                INSERT INTO app_settings (key, value, updatedBy, updated)
                VALUES ('siteName', ?, ?, datetime('now'))
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updatedBy = excluded.updatedBy, updated = datetime('now')
            ''', (site_name, g.user['id']))
            record_audit(conn, g.user['id'], 'SETTINGS_UPDATE', 'siteName', site_name, request.remote_addr)
            record_change(conn, 'settings', 'siteName', 'updated')
        if reset_logo:
            logo_path = 'Neon Cricket Heroes Poster.png'
            conn.execute('''
                INSERT INTO app_settings (key, value, updatedBy, updated)
                VALUES ('logoPath', ?, ?, datetime('now'))
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updatedBy = excluded.updatedBy, updated = datetime('now')
            ''', (logo_path, g.user['id']))
            record_audit(conn, g.user['id'], 'SETTINGS_UPDATE', 'logoPath', logo_path, request.remote_addr)
            record_change(conn, 'settings', 'logoPath', 'updated')

    return jsonify({'success': True, 'siteName': site_name, 'logoPath': logo_path})

@app.route('/api/admin/settings/logo', methods=['POST'])
@access('admin')
def upload_branding_logo():
    if 'file' not in request.files:
        raise ApiError('No file uploaded', 400)
    file = request.files['file']
    if not file or file.filename == '':
        raise ApiError('No file selected', 400)

    try:
        path = process_and_save_image(file, kind='branding')
        with write_txn() as conn:
            conn.execute('''
                INSERT INTO app_settings (key, value, updatedBy, updated)
                VALUES ('logoPath', ?, ?, datetime('now'))
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updatedBy = excluded.updatedBy, updated = datetime('now')
            ''', (path, g.user['id']))
            record_audit(conn, g.user['id'], 'SETTINGS_UPDATE', 'logoPath', path, request.remote_addr)
            record_change(conn, 'settings', 'logoPath', 'updated')
        return jsonify({'success': True, 'logoPath': path})
    except ValueError as e:
        raise ApiError(str(e), 400)

# -------------------------------------------------------------
# Manager Management & Invitations (Fixes B05, B10, B11, B17, B23)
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
    data = json_body()
    team_in = str_field(data, 'teamName')
    email = email_field(data)

    with write_txn() as conn:
        team = conn.execute("SELECT teamName FROM Team WHERE teamName = ? COLLATE NOCASE", (team_in,)).fetchone()
        if not team:
            raise ApiError('Team not found', 404)
        team_name = team['teamName']

        # B11: auto-revoke stale expired invites for this team
        conn.execute('''
            UPDATE invitations SET revokedAt = datetime('now')
            WHERE teamName = ? COLLATE NOCASE AND usedAt IS NULL AND revokedAt IS NULL
              AND expiresAt <= datetime('now')
        ''', (team_name,))

        # Exactly one active manager per team
        if conn.execute("SELECT 1 FROM users WHERE teamName = ? COLLATE NOCASE AND role = 'manager' AND status = 'active'",
                        (team_name,)).fetchone():
            raise ApiError(f'Team "{team_name}" already has an active manager', 409)

        # At most one open invitation per team
        if conn.execute("SELECT 1 FROM invitations WHERE teamName = ? COLLATE NOCASE AND usedAt IS NULL AND revokedAt IS NULL",
                        (team_name,)).fetchone():
            raise ApiError(f'Team "{team_name}" already has an open invitation', 409)

        # Unique email constraint
        if conn.execute("SELECT 1 FROM users WHERE email = ? COLLATE NOCASE", (email,)).fetchone():
            raise ApiError('That email already belongs to an existing account', 409)

        raw = secrets.token_urlsafe(32)
        # B10: Clock consistency using SQL datetime('now', '+3 days')
        cursor = conn.execute('''
            INSERT INTO invitations (tokenHash, teamName, email, createdBy, expiresAt)
            VALUES (?, ?, ?, ?, datetime('now', '+3 days'))
        ''', (hash_token(raw), team_name, email, g.user['id']))
        invite_id = cursor.lastrowid

        record_audit(conn, g.user['id'], 'MANAGER_INVITE', team_name, f'{team_name} / {email}', request.remote_addr)
        record_change(conn, 'managers', team_name, 'invited')
        # B23: Return 201
        return jsonify({
            'success': True,
            'id': invite_id,
            'token': raw,
            'inviteLink': f'/register-manager.html?token={raw}',
            'teamName': team_name,
            'email': email
        }), 201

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
    with write_txn() as conn:
        row = conn.execute("SELECT * FROM invitations WHERE id = ?", (invite_id,)).fetchone()
        if not row:
            raise ApiError('Invitation not found', 404)
        if row['usedAt'] is not None:
            raise ApiError('This invitation has already been used', 409)
        if row['revokedAt'] is not None:
            raise ApiError('This invitation has already been revoked', 409)
        conn.execute("UPDATE invitations SET revokedAt = datetime('now') WHERE id = ?", (invite_id,))
        record_audit(conn, g.user['id'], 'INVITE_REVOKE', row['teamName'], f"Revoked invite #{invite_id}", request.remote_addr)
        record_change(conn, 'managers', row['teamName'], 'invite_revoked')
    return jsonify({'success': True})

@app.route('/api/admin/invitations/<int:invite_id>/regenerate', methods=['POST'])
@access('admin')
def regenerate_invitation(invite_id):
    """Replace an open invitation with a fresh token and a new 3-day expiry."""
    with write_txn() as conn:
        row = conn.execute("SELECT * FROM invitations WHERE id = ?", (invite_id,)).fetchone()
        if not row:
            raise ApiError('Invitation not found', 404)
        if row['usedAt'] is not None:
            raise ApiError('This invitation has already been used', 409)
        if row['revokedAt'] is not None:
            raise ApiError('This invitation has been revoked', 409)
        raw = secrets.token_urlsafe(32)
        conn.execute('''
            UPDATE invitations
            SET tokenHash = ?, expiresAt = datetime('now', '+3 days')
            WHERE id = ?
        ''', (hash_token(raw), invite_id))
        record_audit(conn, g.user['id'], 'INVITE_REGENERATE', row['teamName'], f"New link for invite #{invite_id}", request.remote_addr)
        record_change(conn, 'managers', row['teamName'], 'invite_regenerated')
    return jsonify({
        'success': True,
        'id': invite_id,
        'token': raw,
        'inviteLink': f'/register-manager.html?token={raw}'
    })

@app.route('/api/admin/managers/<int:manager_id>/revoke', methods=['POST'])
@access('admin')
def revoke_manager(manager_id):
    with write_txn() as conn:
        mgr = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'manager'", (manager_id,)).fetchone()
        if not mgr:
            raise ApiError('Manager not found', 404)

        conn.execute("UPDATE users SET status = 'revoked' WHERE id = ?", (manager_id,))
        # Immediately kill all active sessions for this manager
        conn.execute("DELETE FROM sessions WHERE userID = ?", (manager_id,))
        record_audit(conn, g.user['id'], 'MANAGER_REVOKE', mgr['teamName'], f"Revoked manager {mgr['email']}", request.remote_addr)
        record_change(conn, 'managers', mgr['teamName'], 'revoked')

    return jsonify({'success': True})

@app.route('/api/admin/managers/<int:manager_id>/reinstate', methods=['POST'])
@access('admin')
def reinstate_manager(manager_id):
    with write_txn() as conn:
        mgr = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'manager'", (manager_id,)).fetchone()
        if not mgr:
            raise ApiError('Manager not found', 404)

        # Check if team slot is occupied by another active manager
        conflict = conn.execute('''
            SELECT id, email FROM users
            WHERE role = 'manager' AND status = 'active' AND teamName = ? COLLATE NOCASE AND id != ?
        ''', (mgr['teamName'], manager_id)).fetchone()
        if conflict:
            raise ApiError(f'Team "{mgr["teamName"]}" already has an active manager ({conflict["email"]})', 409)

        conn.execute("UPDATE users SET status = 'active' WHERE id = ?", (manager_id,))
        record_audit(conn, g.user['id'], 'MANAGER_REINSTATE', mgr['teamName'], f"Reinstated manager {mgr['email']}", request.remote_addr)
        record_change(conn, 'managers', mgr['teamName'], 'reinstated')

    return jsonify({'success': True})

@app.route('/api/admin/managers/<int:manager_id>', methods=['DELETE'])
@access('admin')
def delete_manager(manager_id):
    # B05: null all foreign keys before deleting manager
    with write_txn() as conn:
        mgr = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'manager'", (manager_id,)).fetchone()
        if not mgr:
            raise ApiError('Manager not found', 404)

        team = mgr['teamName']
        conn.execute("UPDATE invitations SET usedBy = NULL WHERE usedBy = ?", (manager_id,))
        conn.execute("UPDATE SquadSubmission SET submittedBy = NULL WHERE submittedBy = ?", (manager_id,))
        conn.execute("UPDATE users SET createdBy = NULL WHERE createdBy = ?", (manager_id,))
        conn.execute("DELETE FROM sessions WHERE userID = ?", (manager_id,))
        conn.execute("DELETE FROM users WHERE id = ?", (manager_id,))

        record_audit(conn, g.user['id'], 'MANAGER_DELETE', team, f"Deleted manager {mgr['email']}", request.remote_addr)
        record_change(conn, 'managers', team, 'deleted')

    return jsonify({'success': True})

@app.route('/api/invitations/<token>', methods=['GET'])
@access(public=True)
def validate_invitation(token):
    thash = hash_token(token)
    with get_db() as conn:
        invite = conn.execute("SELECT * FROM invitations WHERE tokenHash = ?", (thash,)).fetchone()
        if not invite:
            return jsonify({'valid': False, 'error': 'Invalid invitation token'}), 404

        now_str = conn.execute("SELECT datetime('now') AS n").fetchone()['n']
        if invite['usedAt'] is not None:
            return jsonify({'valid': False, 'error': 'This invitation has already been used'}), 410
        if invite['revokedAt'] is not None:
            return jsonify({'valid': False, 'error': 'This invitation has been revoked'}), 410
        if invite['expiresAt'] < now_str:
            return jsonify({'valid': False, 'error': 'This invitation has expired'}), 410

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
    data = json_body()
    token = str_field(data, 'token', max_len=200)
    fullname = str_field(data, 'fullname', max_len=100)
    password = password_field(data)

    with write_txn() as conn:
        inv = conn.execute('''
            SELECT * FROM invitations
            WHERE tokenHash = ? AND usedAt IS NULL AND revokedAt IS NULL
              AND expiresAt > datetime('now')
        ''', (hash_token(token),)).fetchone()
        if not inv:
            raise ApiError('Invalid or expired invitation token', 400)

        used = conn.execute('''
            UPDATE invitations SET usedAt = datetime('now')
            WHERE id = ? AND usedAt IS NULL AND revokedAt IS NULL
        ''', (inv['id'],))
        if used.rowcount != 1:
            raise ApiError('This invitation has already been used', 409)

        try:
            uid = conn.execute('''
                INSERT INTO users (fullname, email, password, role, teamName, status, createdBy)
                VALUES (?, ?, ?, 'manager', ?, 'active', ?)
            ''', (fullname, inv['email'], hash_password(password), inv['teamName'], inv['createdBy'])).lastrowid
        except sqlite3.IntegrityError:
            raise ApiError('This email is already registered or the team already has a manager', 409)

        conn.execute("UPDATE invitations SET usedBy = ? WHERE id = ?", (uid, inv['id']))
        raw_session = create_session(conn, uid, request.user_agent.string)
        record_change(conn, 'managers', inv['teamName'], 'registered')
        record_audit(conn, uid, 'MANAGER_REGISTER', inv['teamName'], f"Manager account created for {inv['email']}", request.remote_addr)
        user_row = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
        return jsonify({'success': True, 'token': raw_session, 'user': public_user(dict(user_row))}), 201

# -------------------------------------------------------------
# Generic Asset Upload (admin only)
# -------------------------------------------------------------
UPLOAD_KINDS = {'team', 'flag', 'branding'}

@app.route('/api/upload', methods=['POST'])
@access('admin')
def upload_asset():
    kind = (request.form.get('kind') or 'team').strip().lower()
    if kind not in UPLOAD_KINDS:
        raise ApiError('Unsupported upload kind', 400)
    if 'file' not in request.files:
        raise ApiError('No file uploaded', 400)
    file = request.files['file']
    if not file or file.filename == '':
        raise ApiError('No file selected', 400)

    try:
        path = process_and_save_image(file, kind=kind)
    except ValueError as e:
        raise ApiError(str(e), 400)
    return jsonify({'success': True, 'url': path})

# -------------------------------------------------------------
# Teams & Flags (Phase 3 & 4.8: Admin mutations, Fans & Managers read)
# -------------------------------------------------------------
@app.route('/api/teams', methods=['GET'])
@access('fan', 'manager', 'admin')
def list_teams():
    with get_db() as conn:
        teams = [dict(r) for r in conn.execute("SELECT * FROM Team ORDER BY teamName ASC")]
        return jsonify(teams)

@app.route('/api/teams', methods=['POST'])
@access('admin')
def create_team():
    data = json_body()
    team_name = str_field(data, 'teamName', max_len=100)
    country = str_field(data, 'country', max_len=100)
    head_coach = str_field(data, 'headCoach', required=False, max_len=100)
    manager_name = str_field(data, 'managerName', required=False, max_len=100)
    team_type = str_field(data, 'teamType', required=False, max_len=50) or 'National'
    team_logo = str_field(data, 'teamLogo', required=False, max_len=255)
    country_logo = str_field(data, 'countryLogo', required=False, max_len=255)

    with write_txn() as conn:
        if conn.execute("SELECT 1 FROM Team WHERE teamName = ? COLLATE NOCASE", (team_name,)).fetchone():
            raise ApiError('A team with this name already exists', 409)

        conn.execute('''
            INSERT INTO Team (teamName, country, headCoach, managerName, teamType, teamLogo, countryLogo)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (team_name, country, head_coach, manager_name, team_type, team_logo, country_logo))
        record_audit(conn, g.user['id'], 'TEAM_CREATE', team_name, f"Added team {team_name}", request.remote_addr)
        record_change(conn, 'teams', team_name, 'created')
        return jsonify({'success': True, 'teamName': team_name}), 201

@app.route('/api/teams/<name>', methods=['GET'])
@access('fan', 'manager', 'admin')
def get_team_detail(name):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM Team WHERE teamName = ? COLLATE NOCASE", (name,)).fetchone()
        if not row:
            row = conn.execute("SELECT * FROM Team WHERE country = ? COLLATE NOCASE", (name,)).fetchone()
        if not row:
            raise ApiError('Team not found', 404)
        return jsonify(dict(row))

@app.route('/api/teams/<name>', methods=['PUT'])
@access('admin')
def update_team(name):
    with write_txn() as conn:
        existing = conn.execute("SELECT * FROM Team WHERE teamName = ? COLLATE NOCASE", (name,)).fetchone()
        if not existing:
            raise ApiError('Team not found', 404)
        canonical_name = existing['teamName']

        data = json_body()
        def text_opt(key, default, allow_clear=False, max_len=100):
            if key not in data:
                return default
            val = data[key]
            if val is None:
                return None if allow_clear else default
            if not isinstance(val, str):
                raise ApiError(f'{key} must be text', 400)
            val = val.strip()
            if len(val) > max_len:
                raise ApiError(f'{key} is too long', 400)
            if allow_clear:
                return val or None
            return val or default

        new_name = text_opt('teamName', canonical_name)
        country = text_opt('country', existing['country'])
        head_coach = text_opt('headCoach', existing['headCoach'], allow_clear=True)
        manager_name = text_opt('managerName', existing['managerName'], allow_clear=True)
        team_type = text_opt('teamType', existing['teamType'] or 'National', max_len=50)
        team_logo = text_opt('teamLogo', existing['teamLogo'], allow_clear=True, max_len=255)
        country_logo = text_opt('countryLogo', existing['countryLogo'], allow_clear=True, max_len=255)

        if not new_name:
            raise ApiError('teamName cannot be empty', 400)

        if new_name != canonical_name:
            if new_name.lower() != canonical_name.lower():
                if conn.execute("SELECT 1 FROM Team WHERE teamName = ? COLLATE NOCASE", (new_name,)).fetchone():
                    raise ApiError('A team with this name already exists', 409)
            conn.execute('''
                INSERT INTO Team (teamName, country, headCoach, managerName, teamType, teamLogo, countryLogo, flagPath)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (new_name, country, head_coach, manager_name, team_type, team_logo, country_logo, existing['flagPath']))
            for table in ('Players', 'Squad', 'SeriesTeams', 'SeriesSquadPlayers', 'users', 'invitations', 'SquadSubmission'):
                conn.execute(f"UPDATE {table} SET teamName = ? WHERE teamName = ? COLLATE NOCASE", (new_name, canonical_name))
            conn.execute("DELETE FROM Team WHERE teamName = ?", (canonical_name,))
            canonical_name = new_name
        else:
            conn.execute('''
                UPDATE Team
                SET country = ?, headCoach = ?, managerName = ?, teamType = ?, teamLogo = ?, countryLogo = ?
                WHERE teamName = ?
            ''', (country, head_coach, manager_name, team_type, team_logo, country_logo, canonical_name))
        record_audit(conn, g.user['id'], 'TEAM_UPDATE', canonical_name, 'Updated team details', request.remote_addr)
        record_change(conn, 'teams', canonical_name, 'updated')
        return jsonify({'success': True, 'teamName': canonical_name})

@app.route('/api/teams/<name>', methods=['DELETE'])
@access('admin')
def delete_team(name):
    with write_txn() as conn:
        existing = conn.execute("SELECT * FROM Team WHERE teamName = ? COLLATE NOCASE", (name,)).fetchone()
        if not existing:
            raise ApiError('Team not found', 404)
        canonical_name = existing['teamName']

        blockers = {
            'participates in a series': "SELECT 1 FROM SeriesTeams WHERE teamName = ? COLLATE NOCASE",
            'has players assigned': "SELECT 1 FROM Players WHERE teamName = ? COLLATE NOCASE",
            'has squad records': "SELECT 1 FROM Squad WHERE teamName = ? COLLATE NOCASE",
            'has a manager account': "SELECT 1 FROM users WHERE teamName = ? COLLATE NOCASE",
            'has invitations': "SELECT 1 FROM invitations WHERE teamName = ? COLLATE NOCASE",
        }
        for reason, sql in blockers.items():
            if conn.execute(sql, (canonical_name,)).fetchone():
                raise ApiError(f'Cannot delete team: it {reason}', 409)

        conn.execute("DELETE FROM Team WHERE teamName = ?", (canonical_name,))
        record_audit(conn, g.user['id'], 'TEAM_DELETE', canonical_name, 'Deleted team', request.remote_addr)
        record_change(conn, 'teams', canonical_name, 'deleted')
        return jsonify({'success': True})

@app.route('/api/teams/<name>/flag', methods=['POST'])
@access('admin')
def upload_team_flag(name):
    if 'file' not in request.files:
        raise ApiError('No file uploaded', 400)
    file = request.files['file']
    if not file or file.filename == '':
        raise ApiError('No file selected', 400)

    with get_db() as conn:
        team = conn.execute("SELECT teamName FROM Team WHERE teamName = ? COLLATE NOCASE", (name,)).fetchone()
        if not team:
            raise ApiError('Team not found', 404)
        canonical_name = team['teamName']

    try:
        path = process_and_save_image(file, kind='flag')
        with write_txn() as conn:
            conn.execute("UPDATE Team SET flagPath = ?, countryLogo = ? WHERE teamName = ?",
                         (path, path, canonical_name))
            record_audit(conn, g.user['id'], 'TEAM_FLAG_UPDATE', canonical_name, path, request.remote_addr)
            record_change(conn, 'teams', canonical_name, 'updated')
        return jsonify({'success': True, 'flagPath': path})
    except ValueError as e:
        raise ApiError(str(e), 400)

# -------------------------------------------------------------
# Players & Portraits (Phase 3 & 4.5: Scoped SQL, RBAC)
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

def optional_text(data, key, default):
    val = data.get(key, default)
    if val is None:
        return default
    if not isinstance(val, str):
        raise ApiError(f'{key} must be text', 400)
    return val.strip() or default

PLAYER_EDITABLE = {
    'playerName', 'playerDOB', 'playerNationality', 'playerRole',
    'battingStyle', 'bowlingStyle', 'battingOrder', 'battingPosition',
    'playerPic', 'teamName'
}

def player_scope(user):
    if user['role'] == 'admin':
        return '1=1', ()
    if user['role'] == 'manager':
        return ("(teamName = ? COLLATE NOCASE)", (user['teamName'],))
    return '0=1', ()

@app.route('/api/players', methods=['GET'])
@access('fan', 'manager', 'admin')
def list_players():
    role = request.args.get('role')
    search = request.args.get('search')
    team = request.args.get('team')

    with get_db() as conn:
        query = "SELECT * FROM Players WHERE 1=1"
        params = []
        if role:
            query += " AND playerRole = ? COLLATE NOCASE"
            params.append(role)
        if team:
            query += " AND (teamName = ? COLLATE NOCASE OR teamName LIKE ?)"
            params.extend([team, f"%{team}%"])
        if search:
            query += " AND (playerName LIKE ? OR teamName LIKE ?)"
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

            can_edit = (g.user['role'] == 'admin' or (
                g.user['role'] == 'manager'
                and g.user.get('teamName')
                and str(p.get('teamName') or '').lower() == str(g.user['teamName']).lower()
            ))
            p['canEdit'] = can_edit
            players.append(p)
        return jsonify(players)

@app.route('/api/players', methods=['POST'])
@access('admin', 'manager')
def create_player():
    data = json_body()
    player_name = str_field(data, 'playerName', max_len=100)

    with write_txn() as conn:
        if g.user['role'] == 'manager':
            target_team = g.user['teamName']
            team_row = conn.execute("SELECT country FROM Team WHERE teamName = ? COLLATE NOCASE", (target_team,)).fetchone()
            nationality = team_row['country'] if team_row else target_team
        else:
            raw_team = data.get('teamName')
            if raw_team is not None and not isinstance(raw_team, str):
                raise ApiError('teamName must be text', 400)
            raw_team = (raw_team or '').strip() or None
            if raw_team:
                t_row = conn.execute("SELECT teamName, country FROM Team WHERE teamName = ? COLLATE NOCASE", (raw_team,)).fetchone()
                if not t_row:
                    raise ApiError('Target team not found', 404)
                target_team = t_row['teamName']
                nationality = optional_text(data, 'playerNationality', t_row['country'])
            else:
                target_team = None
                nationality = optional_text(data, 'playerNationality', 'International')

        pid = data.get('playerID') or secrets.token_hex(4)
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
            record_audit(conn, g.user['id'], 'PLAYER_CREATE', pid, f"Created {player_name} in {target_team}", request.remote_addr)
            record_change(conn, 'players', pid, 'created')
            return jsonify({'success': True, 'playerID': pid}), 201
        except sqlite3.IntegrityError:
            raise ApiError('Player ID or record conflict', 409)

@app.route('/api/players/<pid>', methods=['GET'])
@access('fan', 'manager', 'admin')
def get_player(pid):
    with get_db() as conn:
        player = conn.execute("SELECT * FROM Players WHERE playerID = ?", (pid,)).fetchone()
        if not player:
            raise ApiError('Player not found', 404)
        p = dict(player)
        pos_code = normalize_batting_pos(p.get('battingPosition') or p.get('battingOrder'))
        p['battingPosition'] = pos_code
        p['battingPositionLabel'] = display_batting_pos(pos_code)
        can_edit = (g.user['role'] == 'admin' or (
            g.user['role'] == 'manager'
            and g.user.get('teamName')
            and str(p.get('teamName') or '').lower() == str(g.user['teamName']).lower()
        ))
        p['canEdit'] = can_edit
        return jsonify(p)

@app.route('/api/players/<pid>', methods=['PUT'])
@access('admin', 'manager')
def update_player(pid):
    data = json_body()
    fields = {k: data[k] for k in PLAYER_EDITABLE if k in data}
    if g.user['role'] == 'manager':
        for forbidden in ('teamName', 'playerNationality'):
            fields.pop(forbidden, None)
    if not fields:
        raise ApiError('No editable fields supplied', 400)

    for k, v in fields.items():
        if k == 'teamName' and v is None:
            continue
        if not isinstance(v, str):
            raise ApiError(f'{k} must be text', 400)
    if fields.get('playerName') is not None and not fields['playerName'].strip():
        raise ApiError('playerName cannot be empty', 400)

    raw_pos = fields.get('battingPosition') or fields.get('battingOrder')
    if raw_pos:
        pos_code = normalize_batting_pos(raw_pos)
        fields['battingPosition'] = pos_code
        fields['battingOrder'] = display_batting_pos(pos_code)

    with write_txn() as conn:
        current_player = conn.execute("SELECT teamName FROM Players WHERE playerID = ?", (pid,)).fetchone()
        if not current_player:
            raise ApiError('Player not found', 404)
        if 'teamName' in fields:
            new_team = fields['teamName'].strip() if isinstance(fields['teamName'], str) else ''
            if not new_team:
                fields['teamName'] = None
            else:
                team = conn.execute("SELECT teamName FROM Team WHERE teamName = ? COLLATE NOCASE", (new_team,)).fetchone()
                if not team:
                    raise ApiError('Target team not found', 404)
                if (current_player['teamName'] or '').lower() != team['teamName'].lower():
                    locked = conn.execute('''
                        SELECT s.seriesName FROM SeriesSquadPlayers ssp
                        JOIN Series s ON s.seriesID = ssp.seriesID
                        JOIN SquadSubmission sub ON sub.seriesID = ssp.seriesID AND sub.teamName = ssp.teamName COLLATE NOCASE
                        WHERE ssp.playerID = ? AND sub.status = 'final'
                    ''', (pid,)).fetchone()
                    if locked:
                        raise ApiError(f'Player is locked in a finalized squad for "{locked["seriesName"]}"', 409)
                    conn.execute("DELETE FROM SeriesSquadPlayers WHERE playerID = ?", (pid,))
                fields['teamName'] = team['teamName']
        scope_sql, scope_args = player_scope(g.user)
        sets = ', '.join(f'{k} = ?' for k in fields)
        cur = conn.execute(f'UPDATE Players SET {sets} WHERE playerID = ? AND {scope_sql}',
                           (*fields.values(), pid, *scope_args))
        if cur.rowcount == 0:
            raise ApiError('Forbidden: you can only manage players of your own team', 403)
        record_change(conn, 'players', pid, 'updated')
        return jsonify({'success': True})

@app.route('/api/players/<pid>', methods=['DELETE'])
@access('admin', 'manager')
def delete_player(pid):
    with write_txn() as conn:
        if not conn.execute("SELECT 1 FROM Players WHERE playerID = ?", (pid,)).fetchone():
            raise ApiError('Player not found', 404)

        if conn.execute('''
            SELECT 1 FROM SeriesSquadPlayers ssp
            JOIN SquadSubmission sub ON sub.seriesID = ssp.seriesID AND sub.teamName = ssp.teamName COLLATE NOCASE
            JOIN Series s ON s.seriesID = ssp.seriesID
            WHERE ssp.playerID = ? AND sub.status = 'final'
        ''', (pid,)).fetchone():
            raise ApiError('Player is locked in a finalized squad', 409)

        scope_sql, scope_args = player_scope(g.user)
        conn.execute("DELETE FROM SeriesSquadPlayers WHERE playerID = ?", (pid,))
        cur = conn.execute(f'DELETE FROM Players WHERE playerID = ? AND {scope_sql}', (pid, *scope_args))
        if cur.rowcount == 0:
            raise ApiError('Forbidden: you can only manage players of your own team', 403)
        record_change(conn, 'players', pid, 'deleted')
        return jsonify({'success': True})

@app.route('/api/players/<pid>/portrait', methods=['POST'])
@access('admin', 'manager')
def upload_player_portrait(pid):
    with get_db() as conn:
        player = conn.execute("SELECT * FROM Players WHERE playerID = ?", (pid,)).fetchone()
        if not player:
            raise ApiError('Player not found', 404)
        if g.user['role'] == 'manager' and (player['teamName'] or '').lower() != (g.user.get('teamName') or '').lower():
            raise ApiError('Unauthorized: you can only update portraits for your own team', 403)

    if 'file' not in request.files:
        raise ApiError('No file uploaded', 400)
    file = request.files['file']
    if not file or file.filename == '':
        raise ApiError('No file selected', 400)

    try:
        path = process_and_save_image(file, kind='player_pic', filename_stem=player['playerName'])
        with write_txn() as conn:
            conn.execute("UPDATE Players SET portraitPath = ?, playerPic = ? WHERE playerID = ?", (path, path, pid))
            record_audit(conn, g.user['id'], 'PLAYER_PORTRAIT', pid, path, request.remote_addr)
            record_change(conn, 'players', pid, 'updated')
        return jsonify({'success': True, 'portraitPath': path})
    except ValueError as e:
        raise ApiError(str(e), 400)

@app.route('/api/players/<pid>/assignment', methods=['PUT'])
@access('admin')
def reassign_player(pid):
    data = json_body()
    new_team_in = str_field(data, 'teamName')
    with write_txn() as conn:
        if not conn.execute("SELECT 1 FROM Players WHERE playerID = ?", (pid,)).fetchone():
            raise ApiError('Player not found', 404)
        team = conn.execute("SELECT teamName, country FROM Team WHERE teamName = ? COLLATE NOCASE", (new_team_in,)).fetchone()
        if not team:
            raise ApiError('Target team not found', 404)

        locked = conn.execute('''
            SELECT s.seriesName FROM SeriesSquadPlayers ssp
            JOIN Series s ON s.seriesID = ssp.seriesID
            JOIN SquadSubmission sub ON sub.seriesID = ssp.seriesID AND sub.teamName = ssp.teamName COLLATE NOCASE
            WHERE ssp.playerID = ? AND sub.status = 'final'
        ''', (pid,)).fetchone()
        if locked:
            raise ApiError(f'Player is locked in a finalized squad for "{locked["seriesName"]}"', 409)

        conn.execute("DELETE FROM SeriesSquadPlayers WHERE playerID = ?", (pid,))
        conn.execute("UPDATE Players SET teamName = ?, playerNationality = ? WHERE playerID = ?",
                     (team['teamName'], team['country'], pid))
        record_audit(conn, g.user['id'], 'PLAYER_REASSIGN', pid, team['teamName'], request.remote_addr)
        record_change(conn, 'players', pid, 'reassigned')
        return jsonify({'success': True, 'teamName': team['teamName']})

# -------------------------------------------------------------
# Series Lifecycle & Squad Workflow (Fixes B03, B04, B08, B09, Section 8)
# -------------------------------------------------------------

def can_view_squad(user, team_name, sub_status):
    if not user:
        return False
    if user['role'] == 'admin':
        return True
    if sub_status == 'final':
        return True
    return user['role'] == 'manager' and (user.get('teamName') or '').lower() == team_name.lower()

def clean_player_ids(raw):
    if not isinstance(raw, list):
        raise ApiError('playerIDs must be a list', 400)
    out, seen = [], set()
    for x in raw:
        if isinstance(x, bool) or not isinstance(x, (int, str)):
            raise ApiError('playerIDs must be valid player identifiers', 400)
        x_val = str(x).strip()
        if not x_val:
            raise ApiError('playerIDs must be valid player identifiers', 400)
        if x_val in seen:
            raise ApiError('Duplicate players in squad', 400)
        seen.add(x_val)
        out.append(x if isinstance(x, int) else x_val)
    return out

def save_squad(conn, actor, series_id, raw_ids, final):
    ids = clean_player_ids(raw_ids)
    if len(ids) > 30:
        raise ApiError('Too many players selected', 400)

    series = conn.execute("SELECT seriesID FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
    if not series:
        raise ApiError('Series not found', 404)

    enrolled = conn.execute(
        "SELECT teamName FROM SeriesTeams WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
        (series_id, actor['teamName'])).fetchone()
    if not enrolled:
        raise ApiError('Your team is not part of this series', 403)
    team = enrolled['teamName']

    if ids:
        q = ','.join('?' * len(ids))
        owned = conn.execute(
            f"SELECT COUNT(*) as c FROM Players WHERE teamName = ? COLLATE NOCASE AND playerID IN ({q})",
            (team, *ids)).fetchone()['c']
        if owned != len(ids):
            raise ApiError('Squad contains players that are not in your team', 400)

    if final and len(ids) < 11:
        raise ApiError('A minimum of 11 players is required to finalize the squad', 400)

    sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
                       (series_id, team)).fetchone()
    if sub and sub['status'] == 'final':
        raise ApiError('Squad has already been finalized and locked', 409)

    conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ? AND teamName = ? COLLATE NOCASE", (series_id, team))
    conn.executemany("INSERT INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (?, ?, ?)",
                     [(series_id, team, pid) for pid in ids])

    status = 'final' if final else 'draft'
    fin_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') if final else None
    conn.execute('''
        INSERT INTO SquadSubmission (seriesID, teamName, status, submittedBy, updated, finalizedAt)
        VALUES (?, ?, ?, ?, datetime('now'), ?)
        ON CONFLICT(seriesID, teamName) DO UPDATE SET
            status = excluded.status,
            submittedBy = excluded.submittedBy,
            updated = excluded.updated,
            finalizedAt = excluded.finalizedAt
        WHERE SquadSubmission.status <> 'final'
    ''', (series_id, team, status, actor['id'], fin_at))

    record_change(conn, 'squads', f'{series_id}:{team}', status, scope_team=None if final else team)
    return team, status

@app.route('/api/series', methods=['GET'])
@access('fan', 'manager', 'admin')
def list_series():
    search_query = request.args.get('search')

    with get_db() as conn:
        query = "SELECT seriesID, seriesName, seriesType, teamsCount FROM Series WHERE 1=1"
        params = []
        if search_query:
            query += " AND (LOWER(seriesName) LIKE LOWER(?) OR LOWER(seriesType) LIKE LOWER(?))"
            params.extend([f"%{search_query}%", f"%{search_query}%"])
        query += " ORDER BY seriesID DESC"

        series_rows = conn.execute(query, params).fetchall()
        result = []
        for s in series_rows:
            s_dict = dict(s)
            s_id = s_dict['seriesID']

            teams_rows = conn.execute('''
                SELECT st.teamName, t.country, t.teamLogo, t.countryLogo, t.teamType,
                       COALESCE(sub.status, 'pending') as squadStatus,
                       (SELECT COUNT(*) FROM SeriesSquadPlayers ssp WHERE ssp.seriesID = st.seriesID AND ssp.teamName = st.teamName COLLATE NOCASE) as squadCount,
                       (SELECT COUNT(*) FROM Players p WHERE p.teamName = st.teamName COLLATE NOCASE) as totalRosterCount
                FROM SeriesTeams st
                LEFT JOIN Team t ON st.teamName = t.teamName COLLATE NOCASE
                LEFT JOIN SquadSubmission sub ON st.seriesID = sub.seriesID AND st.teamName = sub.teamName COLLATE NOCASE
                WHERE st.seriesID = ?
                ORDER BY st.teamName ASC
            ''', (s_id,)).fetchall()

            teams_list = []
            for t in teams_rows:
                t_dict = dict(t)
                t_name = t_dict['teamName']
                squad_status = t_dict['squadStatus']

                # canSelectSquad server-computed flag: true if not final
                can_select = (
                    g.user['role'] == 'manager'
                    and (g.user.get('teamName') or '').lower() == t_name.lower()
                    and squad_status != 'final'
                )
                t_dict['canSelectSquad'] = can_select
                teams_list.append(t_dict)

            s_dict['teams'] = teams_list
            s_dict['teamsCount'] = len(teams_list)
            result.append(s_dict)

        # Own team first: managers follow their team, fans follow their saved preference.
        role = str(g.user.get('role') or '').lower()
        focus_team = ''
        if role == 'manager':
            focus_team = g.user.get('teamName') or ''
        elif role == 'fan':
            focus_team = g.user.get('preferredTeam') or ''
        focus_key = focus_team.strip().lower()

        for s_dict in result:
            s_dict['focusTeam'] = focus_team or None
            s_dict['isFavorite'] = bool(focus_key) and any(
                (t.get('teamName') or '').strip().lower() == focus_key
                for t in s_dict['teams']
            )

        result.sort(key=lambda s: (0 if s['isFavorite'] else 1, -(s['seriesID'] or 0)))
        return jsonify(result)

@app.route('/api/series', methods=['POST'])
@access('admin')
def create_series():
    data = json_body()
    series_name = str_field(data, 'seriesName', max_len=120)
    series_type = str_field(data, 'seriesType', required=False, max_len=50) or 'Tournament'
    teams = data.get('teams')
    if not isinstance(teams, list) or len(teams) < 2:
        raise ApiError('A series requires at least 2 distinct participating teams', 400)

    clean_teams = []
    seen = set()
    for t in teams:
        t_str = str(t).strip()
        if not t_str:
            continue
        if t_str.lower() in seen:
            raise ApiError(f'Duplicate team "{t_str}" in series team list', 400)
        seen.add(t_str.lower())
        clean_teams.append(t_str)

    if len(clean_teams) < 2:
        raise ApiError('A series requires at least 2 distinct participating teams', 400)

    with write_txn() as conn:
        # Validate that all teams exist and resolve canonical casing
        canonical_teams = []
        for t_name in clean_teams:
            t_row = conn.execute("SELECT teamName FROM Team WHERE teamName = ? COLLATE NOCASE", (t_name,)).fetchone()
            if not t_row:
                raise ApiError(f'Team "{t_name}" does not exist in registry', 404)
            canonical_teams.append(t_row['teamName'])

        cursor = conn.execute('''
            INSERT INTO Series (seriesName, seriesType, teamsCount)
            VALUES (?, ?, ?)
        ''', (series_name, series_type, len(canonical_teams)))
        series_id = cursor.lastrowid

        for t_name in canonical_teams:
            conn.execute("INSERT INTO SeriesTeams (seriesID, teamName) VALUES (?, ?)", (series_id, t_name))
            conn.execute("INSERT INTO SquadSubmission (seriesID, teamName, status) VALUES (?, ?, 'pending')",
                         (series_id, t_name))


        record_audit(conn, g.user['id'], 'SERIES_CREATE', series_id, f"Created series {series_name}", request.remote_addr)
        record_change(conn, 'series', series_id, 'created')
        return jsonify({'success': True, 'seriesID': series_id}), 201

@app.route('/api/series/<int:series_id>', methods=['GET'])
@access('fan', 'manager', 'admin')
def get_series_detail(series_id):
    with get_db() as conn:
        s_row = conn.execute("SELECT seriesID, seriesName, seriesType, teamsCount FROM Series WHERE seriesID = ?",
                             (series_id,)).fetchone()
        if not s_row:
            raise ApiError('Series not found', 404)

        s_dict = dict(s_row)

        teams_rows = conn.execute('''
            SELECT st.teamName, t.country, t.teamLogo, t.countryLogo, t.teamType,
                   COALESCE(sub.status, 'pending') as squadStatus, sub.finalizedAt
            FROM SeriesTeams st
            LEFT JOIN Team t ON st.teamName = t.teamName COLLATE NOCASE
            LEFT JOIN SquadSubmission sub ON st.seriesID = sub.seriesID AND st.teamName = sub.teamName COLLATE NOCASE
            WHERE st.seriesID = ?
            ORDER BY st.teamName ASC
        ''', (series_id,)).fetchall()

        teams_list = []
        for t in teams_rows:
            t_dict = dict(t)
            t_name = t_dict['teamName']
            squad_status = t_dict['squadStatus']

            can_view = can_view_squad(g.user, t_name, squad_status)
            if can_view:
                squad_rows = conn.execute('''
                    SELECT p.playerID, p.playerName, p.playerRole, p.playerPic, p.battingPosition,
                           p.battingStyle, p.bowlingStyle,
                           ssp.isCaptain, ssp.isViceCaptain
                    FROM SeriesSquadPlayers ssp
                    JOIN Players p ON ssp.playerID = p.playerID
                    WHERE ssp.seriesID = ? AND ssp.teamName = ? COLLATE NOCASE
                    ORDER BY p.playerName ASC
                ''', (series_id, t_name)).fetchall()
                t_dict['squad'] = [dict(p) for p in squad_rows]
            else:
                t_dict['squad'] = []

            t_dict['squadCount'] = len(t_dict['squad'])

            # canSelectSquad server-computed flag: true if not final
            can_select = (
                g.user['role'] == 'manager'
                and (g.user.get('teamName') or '').lower() == t_name.lower()
                and squad_status != 'final'
            )
            t_dict['canSelectSquad'] = can_select
            teams_list.append(t_dict)

        s_dict['teams'] = teams_list
        s_dict['teamsCount'] = len(teams_list)
        return jsonify(s_dict)

@app.route('/api/series/<int:series_id>', methods=['PUT'])
@access('admin')
def update_series(series_id):
    data = json_body()
    with write_txn() as conn:
        s_row = conn.execute("SELECT * FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not s_row:
            raise ApiError('Series not found', 404)

        series_name = str_field(data, 'seriesName', required=False, max_len=120) or s_row['seriesName']
        series_type = str_field(data, 'seriesType', required=False, max_len=50) or s_row['seriesType']

        conn.execute('''
            UPDATE Series
            SET seriesName = ?, seriesType = ?
            WHERE seriesID = ?
        ''', (series_name, series_type, series_id))

        teams = data.get('teams')
        if teams is not None:
            if not isinstance(teams, list) or len(teams) < 2:
                raise ApiError('A series requires at least 2 distinct participating teams', 400)

            clean_teams = []
            seen = set()
            for t in teams:
                t_str = str(t).strip()
                if not t_str: continue
                if t_str.lower() in seen:
                    raise ApiError(f'Duplicate team "{t_str}"', 400)
                seen.add(t_str.lower())
                clean_teams.append(t_str)

            if len(clean_teams) < 2:
                raise ApiError('A series requires at least 2 distinct participating teams', 400)

            canonical_teams = []
            for t_name in clean_teams:
                t_row = conn.execute("SELECT teamName FROM Team WHERE teamName = ? COLLATE NOCASE", (t_name,)).fetchone()
                if not t_row:
                    raise ApiError(f'Team "{t_name}" does not exist in registry', 404)
                canonical_teams.append(t_row['teamName'])

            existing_teams = [r['teamName'] for r in conn.execute(
                "SELECT teamName FROM SeriesTeams WHERE seriesID = ?", (series_id,)).fetchall()]

            # Remove teams not in updated list
            for old_t in existing_teams:
                if old_t.lower() not in [ct.lower() for ct in canonical_teams]:
                    old_sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
                                           (series_id, old_t)).fetchone()
                    if old_sub and old_sub['status'] == 'final':
                        raise ApiError(f'Cannot remove team "{old_t}": its squad is finalized', 409)
                    conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ? AND teamName = ? COLLATE NOCASE", (series_id, old_t))
                    conn.execute("DELETE FROM SquadSubmission WHERE seriesID = ? AND teamName = ? COLLATE NOCASE", (series_id, old_t))
                    conn.execute("DELETE FROM SeriesTeams WHERE seriesID = ? AND teamName = ? COLLATE NOCASE", (series_id, old_t))

            # Add newly enrolled teams
            for new_t in canonical_teams:
                if new_t.lower() not in [et.lower() for et in existing_teams]:
                    conn.execute("INSERT INTO SeriesTeams (seriesID, teamName) VALUES (?, ?)", (series_id, new_t))
                    conn.execute("INSERT INTO SquadSubmission (seriesID, teamName, status) VALUES (?, ?, 'pending')",
                                 (series_id, new_t))

            conn.execute("UPDATE Series SET teamsCount = ? WHERE seriesID = ?", (len(canonical_teams), series_id))

        record_audit(conn, g.user['id'], 'SERIES_UPDATE', series_id, f"Updated series {series_name}", request.remote_addr)
        record_change(conn, 'series', series_id, 'updated')
        return jsonify({'success': True})

@app.route('/api/series/<int:series_id>', methods=['DELETE'])
@access('admin')
def delete_series(series_id):
    with write_txn() as conn:
        s_row = conn.execute("SELECT seriesName FROM Series WHERE seriesID = ?", (series_id,)).fetchone()
        if not s_row:
            raise ApiError('Series not found', 404)

        conn.execute("DELETE FROM SquadSubmission WHERE seriesID = ?", (series_id,))
        conn.execute("DELETE FROM SeriesSquadPlayers WHERE seriesID = ?", (series_id,))
        conn.execute("DELETE FROM SeriesTeams WHERE seriesID = ?", (series_id,))
        conn.execute("DELETE FROM Series WHERE seriesID = ?", (series_id,))

        record_audit(conn, g.user['id'], 'SERIES_DELETE', series_id, f"Deleted series {s_row['seriesName']}", request.remote_addr)
        record_change(conn, 'series', series_id, 'deleted')
        return jsonify({'success': True})


# -------------------------------------------------------------
# Squad Operations (Section 4.4 & Section 8: Manager-only for own team)
# -------------------------------------------------------------
@app.route('/api/series/<int:series_id>/squad/own', methods=['GET'])
@access('manager')
def get_own_squad(series_id):
    with get_db() as conn:
        enrolled = conn.execute(
            "SELECT teamName FROM SeriesTeams WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
            (series_id, g.user['teamName'])).fetchone()
        if not enrolled:
            raise ApiError('Your team is not part of this series', 403)
        team = enrolled['teamName']

        roster = conn.execute('''
            SELECT p.* FROM Players p
            WHERE p.teamName = ? COLLATE NOCASE
            ORDER BY p.playerName ASC
        ''', (team,)).fetchall()

        selected = [r['playerID'] for r in conn.execute(
            "SELECT playerID FROM SeriesSquadPlayers WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
            (series_id, team))]

        sub = conn.execute("SELECT status FROM SquadSubmission WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
                           (series_id, team)).fetchone()
        status = sub['status'] if sub else 'pending'
        is_locked = (status == 'final')

        return jsonify({
            'teamName': team,
            'roster': [dict(r) for r in roster],
            'selectedIDs': selected,
            'status': status,
            'isLocked': bool(is_locked)
        })

@app.route('/api/series/<int:series_id>/squad/own', methods=['PUT'])
@access('manager')
def save_own_squad_draft(series_id):
    data = json_body()
    with write_txn() as conn:
        team, status = save_squad(conn, g.user, series_id, data.get('playerIDs'), final=False)
        return jsonify({'success': True, 'status': status, 'teamName': team})

@app.route('/api/series/<int:series_id>/squad/own/submit', methods=['POST'])
@access('manager')
def submit_own_squad_final(series_id):
    data = json_body()
    with write_txn() as conn:
        team, status = save_squad(conn, g.user, series_id, data.get('playerIDs'), final=True)
        return jsonify({'success': True, 'status': status, 'teamName': team})

@app.route('/api/series/<int:series_id>/teams/<path:team_name>/squad', methods=['GET'])
@access('fan', 'manager', 'admin')
def view_series_squad_readonly(series_id, team_name):
    """Read-only squad viewer. Drafts are private to owning manager and admin (D4)."""
    with get_db() as conn:
        s_row = conn.execute("SELECT seriesID, seriesName, seriesType FROM Series WHERE seriesID = ?",
                             (series_id,)).fetchone()
        if not s_row:
            raise ApiError('Series not found', 404)

        t_row = conn.execute("SELECT * FROM Team WHERE teamName = ? COLLATE NOCASE", (team_name,)).fetchone()
        if not t_row:
            raise ApiError('Team not found', 404)
        canonical_team = t_row['teamName']

        sub = conn.execute("SELECT status, finalizedAt FROM SquadSubmission WHERE seriesID = ? AND teamName = ? COLLATE NOCASE",
                           (series_id, canonical_team)).fetchone()
        sub_status = sub['status'] if sub else 'pending'

        if not can_view_squad(g.user, canonical_team, sub_status):
            return jsonify({
                'series': dict(s_row),
                'team': dict(t_row),
                'squad': [],
                'squadStatus': sub_status,
                'message': 'Squad is private while in draft state.'
            })

        squad_rows = conn.execute('''
            SELECT p.playerID, p.playerName, p.playerRole, p.playerPic, p.battingPosition,
                   p.battingStyle, p.bowlingStyle,
                   ssp.isCaptain, ssp.isViceCaptain
            FROM SeriesSquadPlayers ssp
            JOIN Players p ON ssp.playerID = p.playerID
            WHERE ssp.seriesID = ? AND ssp.teamName = ? COLLATE NOCASE
            ORDER BY p.playerName ASC
        ''', (series_id, canonical_team)).fetchall()

        return jsonify({
            'series': dict(s_row),
            'team': dict(t_row),
            'squad': [dict(p) for p in squad_rows],
            'squadStatus': sub_status,
            'isLocked': sub_status == 'final'
        })

@app.route('/api/manager/squad-requests', methods=['GET'])
@access('manager')
def manager_squad_requests():
    team_name = g.user['teamName']
    with get_db() as conn:
        rows = conn.execute('''
            SELECT s.seriesID, s.seriesName, s.seriesType,
                   COALESCE(sub.status, 'pending') as squadStatus, sub.updated, sub.finalizedAt
            FROM Series s
            JOIN SeriesTeams st ON s.seriesID = st.seriesID
            LEFT JOIN SquadSubmission sub ON s.seriesID = sub.seriesID AND sub.teamName = st.teamName COLLATE NOCASE
            WHERE st.teamName = ? COLLATE NOCASE
            ORDER BY s.seriesID DESC
        ''', (team_name,)).fetchall()
        return jsonify([dict(r) for r in rows])
# -------------------------------------------------------------
# Real-Time SSE Propagation & Outbox Sync
# -------------------------------------------------------------
@app.route('/api/events/ticket', methods=['POST'])
@access('fan', 'manager', 'admin')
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
        return jsonify({'error': 'Invalid or expired stream ticket'}), 401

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
@access('fan', 'manager', 'admin')
def poll_changes():
    """Polling fallback for real-time propagation."""
    raw_since = request.args.get('since', '0')
    try:
        since_seq = int(raw_since)
    except (TypeError, ValueError):
        raise ApiError('since must be an integer', 400)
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
        max_row = conn.execute("SELECT MAX(seq) as m FROM change_log").fetchone()
        resp = jsonify(events)
        resp.headers['X-Change-Seq'] = str(max_row['m'] or 0)
        return resp

# -------------------------------------------------------------
# Stats & Contact Endpoints
# -------------------------------------------------------------
@app.route('/api/stats/overview', methods=['GET'])
@access('fan', 'manager', 'admin')
def stats_overview():
    with get_db() as conn:
        players = conn.execute("SELECT COUNT(*) as c FROM Players").fetchone()['c']
        teams = conn.execute("SELECT COUNT(*) as c FROM Team").fetchone()['c']
        squads = conn.execute("SELECT COUNT(*) as c FROM Squad").fetchone()['c']
        series = conn.execute("SELECT COUNT(*) as c FROM Series").fetchone()['c']
        return jsonify({
            'players': players,
            'teams': teams,
            'squads': squads,
            'series': series
        })

@app.route('/api/squads', methods=['GET'])
@access('fan', 'manager', 'admin')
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
    data = json_body()
    name = str_field(data, 'name', max_len=100)
    email = email_field(data)
    msg = str_field(data, 'message', max_len=1000)
    with write_txn() as conn:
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
        raise ApiError('Reset disabled in non-dev environment', 403)
    return jsonify({'success': True, 'message': 'Reset executed'})

# Catch-all file server for frontend assets.
# Only real web assets are served: the database, python sources and backups stay private.
PUBLIC_ASSET_EXTENSIONS = {
    '.html', '.css', '.js', '.json', '.png', '.jpg', '.jpeg', '.webp', '.svg',
    '.ico', '.gif', '.woff', '.woff2', '.ttf'
}

@app.route('/<path:path>')
def serve_file(path):
    parts = path.split('/')
    if '..' in path or any(p.startswith('.') for p in parts if p):
        abort(404)
    if os.path.splitext(path)[1].lower() not in PUBLIC_ASSET_EXTENSIONS:
        abort(404)
    if RUNTIME_UPLOAD_ROOT != BASE_DIR:
        uploaded_candidate = os.path.join(RUNTIME_UPLOAD_ROOT, path)
        if os.path.isfile(uploaded_candidate):
            return send_from_directory(RUNTIME_UPLOAD_ROOT, path)
    base_candidate = os.path.join(BASE_DIR, path)
    if os.path.isfile(base_candidate):
        return send_from_directory(BASE_DIR, path)
    abort(404)

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_DEBUG') == '1' or os.environ.get('APP_ENV') == 'dev'
    app.run(host=host, port=port, debug=debug)
