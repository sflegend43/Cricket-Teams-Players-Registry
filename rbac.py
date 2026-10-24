import hashlib
import secrets
import datetime
import time
from functools import wraps
from flask import request, jsonify, g

LOGIN_ATTEMPTS = {}  # key -> [timestamps]

def is_throttled(key, max_attempts=5, window_sec=60):
    now = time.time()
    history = LOGIN_ATTEMPTS.get(key, [])
    # filter timestamps within window
    history = [t for t in history if now - t < window_sec]
    if len(history) >= max_attempts:
        LOGIN_ATTEMPTS[key] = history
        return True
    history.append(now)
    LOGIN_ATTEMPTS[key] = history
    return False

def reset_throttle(key):
    LOGIN_ATTEMPTS.pop(key, None)

def public_user(user_dict):
    if not user_dict:
        return None
    return {
        'id': user_dict['id'],
        'fullname': user_dict['fullname'],
        'email': user_dict['email'],
        'role': user_dict['role'].lower(),
        'teamName': user_dict.get('teamName'),
        'status': user_dict.get('status', 'active'),
        'avatarPath': user_dict.get('avatarPath'),
        'created': user_dict.get('created'),
        'lastLogin': user_dict.get('lastLogin')
    }

def hash_token(raw_token):
    return hashlib.sha256(raw_token.strip().encode('utf-8')).hexdigest()

def create_session(conn, user_id, user_agent=None):
    raw_token = secrets.token_urlsafe(32)
    thash = hash_token(raw_token)
    expires_at = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
    conn.execute('''
        INSERT INTO sessions (tokenHash, userID, expiresAt, userAgent, lastSeen)
        VALUES (?, ?, ?, ?, datetime('now'))
    ''', (thash, user_id, expires_at, user_agent or ''))
    return raw_token

def resolve_session(conn, raw_token):
    if not raw_token:
        return None
    thash = hash_token(raw_token)
    row = conn.execute('''
        SELECT s.tokenHash, s.expiresAt, s.lastSeen,
               u.id, u.fullname, u.email, u.role, u.teamName, u.status, u.avatarPath, u.created
        FROM sessions s
        JOIN users u ON s.userID = u.id
        WHERE s.tokenHash = ?
    ''', (thash,)).fetchone()

    if not row:
        return None

    # Check status
    if row['status'] != 'active':
        conn.execute("DELETE FROM sessions WHERE tokenHash = ?", (thash,))
        return None

    # Check expiry
    now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if row['expiresAt'] < now_str:
        conn.execute("DELETE FROM sessions WHERE tokenHash = ?", (thash,))
        return None

    # Sliding expiry: extend for another 7 days
    new_expires = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
    conn.execute('''
        UPDATE sessions SET lastSeen = datetime('now'), expiresAt = ? WHERE tokenHash = ?
    ''', (new_expires, thash))

    return dict(row)

def revoke_session(conn, raw_token):
    if not raw_token:
        return
    conn.execute("DELETE FROM sessions WHERE tokenHash = ?", (hash_token(raw_token),))

def revoke_all_sessions(conn, user_id, except_token=None):
    if except_token:
        thash = hash_token(except_token)
        conn.execute("DELETE FROM sessions WHERE userID = ? AND tokenHash != ?", (user_id, thash))
    else:
        conn.execute("DELETE FROM sessions WHERE userID = ?", (user_id,))

def record_change(conn, entity, entity_key, action, scope_team=None, scope_user_id=None):
    conn.execute('''
        INSERT INTO change_log (entity, entityKey, action, scopeTeam, scopeUserID)
        VALUES (?, ?, ?, ?, ?)
    ''', (entity, str(entity_key) if entity_key is not None else None, action, scope_team, scope_user_id))

def record_audit(conn, user_id, action, target=None, detail=None, ip=None):
    conn.execute('''
        INSERT INTO audit_log (userID, action, target, detail, ip)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, action, target, detail, ip))

def access(*allowed_roles, public=False):
    normalized_roles = [r.lower() for r in allowed_roles]
    def decorator(f):
        f._rbac_policy = {
            'roles': normalized_roles,
            'public': public
        }
        @wraps(f)
        def wrapper(*args, **kwargs):
            user = getattr(g, 'user', None)
            if public:
                return f(*args, **kwargs)

            if not user:
                return jsonify({'error': 'Authentication required'}), 401

            if user.get('status') != 'active':
                return jsonify({'error': 'Account revoked'}), 401

            user_role = str(user.get('role', '')).lower()
            if normalized_roles and user_role not in normalized_roles:
                return jsonify({'error': f'Forbidden. Required role: {", ".join(normalized_roles)}'}), 403

            return f(*args, **kwargs)
        return wrapper
    return decorator

def setup_rbac(app, get_db_func):
    @app.before_request
    def resolve_auth_context():
        # Extract Bearer token
        header = request.headers.get('Authorization', '')
        token = ''
        if header.lower().startswith('bearer '):
            token = header[7:].strip()

        g.raw_token = token
        g.user = None
        g.session = None

        if token:
            try:
                with get_db_func() as conn:
                    user_data = resolve_session(conn, token)
                    if user_data:
                        g.user = user_data
                        g.session = {'tokenHash': user_data['tokenHash']}
            except Exception:
                g.user = None

        # Deny-by-default on /api/ routes
        if request.path.startswith('/api/'):
            # Allow OPTIONS preflight
            if request.method == 'OPTIONS':
                return

            endpoint = request.endpoint
            if not endpoint:
                return jsonify({'error': 'Endpoint not found'}), 404

            view_func = app.view_functions.get(endpoint)
            # Check if view function has _rbac_policy
            policy = getattr(view_func, '_rbac_policy', None)
            if policy is None:
                # Deny by default: any /api route without @access decorator is blocked!
                return jsonify({'error': 'Access policy undefined (deny-by-default)'}), 403

    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        if request.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
        return response
