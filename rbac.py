import os
import re
import time
import sqlite3
import secrets
import hashlib
import datetime
from functools import wraps
from contextlib import contextmanager
from flask import request, jsonify, g
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'cricket_stats.db')

LOGIN_ATTEMPTS = {}  # key -> [timestamps]

CURRENT_DB_PATH_FUNC = None

def register_db_path_getter(func):
    global CURRENT_DB_PATH_FUNC
    CURRENT_DB_PATH_FUNC = func

def new_conn(db_path=None):
    if db_path is None:
        if CURRENT_DB_PATH_FUNC:
            db_path = CURRENT_DB_PATH_FUNC()
        else:
            db_path = DB_PATH
    conn = sqlite3.connect(db_path, timeout=5, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    conn.execute('PRAGMA busy_timeout = 5000')
    conn.execute('PRAGMA journal_mode = WAL')
    return conn

@contextmanager
def write_txn(db_path=None):
    """All write handlers use this. Guards and writes share one IMMEDIATE transaction."""
    conn = new_conn(db_path)
    try:
        conn.execute('BEGIN IMMEDIATE')
        yield conn
        conn.execute('COMMIT')
    except Exception:
        if conn.in_transaction:
            conn.execute('ROLLBACK')
        raise
    finally:
        conn.close()

# ---------------------------------------------------------------------
# Errors and Validation Helpers (B12, B14, B15, B21)
# ---------------------------------------------------------------------
class ApiError(Exception):
    def __init__(self, message, status=400, **extra):
        super().__init__(message)
        self.message = message
        self.status = status
        self.extra = extra

def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError('A JSON object body is required', 400)
    return data

def str_field(data, key, *, required=True, max_len=200):
    v = data.get(key)
    if v is None or v == '':
        if required:
            raise ApiError(f'{key} is required', 400)
        return ''
    if not isinstance(v, str):
        raise ApiError(f'{key} must be text', 400)
    v = v.strip()
    if required and not v:
        raise ApiError(f'{key} is required', 400)
    if len(v) > max_len:
        raise ApiError(f'{key} is too long (max {max_len})', 400)
    return v

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

def email_field(data, key='email'):
    v = str_field(data, key, max_len=254).lower()
    if not EMAIL_RE.match(v):
        raise ApiError('A valid email address is required', 400)
    return v

def password_field(data, key='password'):
    v = data.get(key)
    if not isinstance(v, str) or not (8 <= len(v) <= 128):
        raise ApiError('Password must be 8 to 128 characters', 400)
    return v

def hash_password(pw):
    return generate_password_hash(pw, method='pbkdf2:sha256')  # B15

# ---------------------------------------------------------------------
# Throttling & Public User Data
# ---------------------------------------------------------------------
def is_throttled(key, max_attempts=5, window_sec=60):
    now = time.time()
    history = LOGIN_ATTEMPTS.get(key, [])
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
        'preferredTeam': user_dict.get('preferredTeam'),
        'avatarPath': user_dict.get('avatarPath'),
        'created': user_dict.get('created'),
        'lastLogin': user_dict.get('lastLogin')
    }

def hash_token(raw_token):
    return hashlib.sha256(raw_token.strip().encode('utf-8')).hexdigest()

def _get_session_serializer():
    secret = os.environ.get('SECRET_KEY')
    if os.environ.get('VERCEL') and secret:
        return URLSafeTimedSerializer(secret, salt='cricket-session-v1')
    return None

def create_session(conn, user_id, user_agent=None):
    serializer = _get_session_serializer()
    if serializer:
        raw_token = 'v1.' + serializer.dumps({'uid': user_id, 'jti': secrets.token_urlsafe(16)})
    else:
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
               u.id, u.fullname, u.email, u.role, u.teamName, u.status, u.avatarPath,
               u.preferredTeam, u.created
        FROM sessions s
        JOIN users u ON s.userID = u.id
        WHERE s.tokenHash = ?
    ''', (thash,)).fetchone()

    if not row:
        serializer = _get_session_serializer()
        if serializer and raw_token.startswith('v1.'):
            try:
                payload = serializer.loads(raw_token[3:], max_age=7 * 24 * 3600)
                uid = payload.get('uid')
            except (BadSignature, SignatureExpired):
                return None
            if not uid:
                return None
            user_row = conn.execute('''
                SELECT id, fullname, email, role, teamName, status, avatarPath,
                       preferredTeam, created
                FROM users
                WHERE id = ?
            ''', (uid,)).fetchone()
            if not user_row or user_row['status'] != 'active':
                return None
            data = dict(user_row)
            data['tokenHash'] = thash
            return data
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

    # Sliding expiry (B20): in the session resolver, update only when stale (> 1 hour)
    conn.execute('''
        UPDATE sessions
        SET lastSeen = datetime('now'), expiresAt = datetime('now', '+7 days')
        WHERE tokenHash = ? AND lastSeen < datetime('now', '-1 hour')
    ''', (thash,))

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

# ---------------------------------------------------------------------
# RBAC Decorator & Startup Assertion (B01, D1)
# ---------------------------------------------------------------------
def access(*allowed_roles, public=False):
    roles = frozenset(r.lower() for r in allowed_roles)
    if not public and not roles:
        raise ValueError("access() needs at least one role, or public=True")

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if public:
                return f(*args, **kwargs)

            user = getattr(g, 'user', None)
            if not user:
                return jsonify({'error': 'Authentication required'}), 401

            if user.get('status') != 'active':
                return jsonify({'error': 'Account revoked'}), 401

            user_role = str(user.get('role', '')).lower()
            if user_role not in roles:
                return jsonify({'error': 'Forbidden'}), 403

            return f(*args, **kwargs)

        wrapper._rbac_policy = {'roles': sorted(roles), 'public': public}
        f._rbac_policy = {'roles': sorted(roles), 'public': public}
        return wrapper
    return decorator

PUBLIC_WRITE_ALLOWLIST = {'register', 'login', 'register_manager', 'handle_contact'}

def assert_rbac_policies(app):
    problems = []
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith('/api/'):
            continue
        fn = app.view_functions.get(rule.endpoint)
        policy = getattr(fn, '_rbac_policy', None)
        if policy is None:
            problems.append(f"{rule.rule} has no @access policy")
            continue
        writes = rule.methods & {'POST', 'PUT', 'PATCH', 'DELETE'}
        if writes and policy['public'] and rule.endpoint not in PUBLIC_WRITE_ALLOWLIST:
            problems.append(f"{rule.rule} {sorted(writes)} must not be public")
    if problems:
        raise RuntimeError("RBAC policy violations:\n  " + "\n  ".join(problems))

def setup_rbac(app, get_db_func):
    @app.errorhandler(ApiError)
    def _api_error(e):
        payload = {'error': e.message}
        payload.update(e.extra)
        return jsonify(payload), e.status

    @app.errorhandler(sqlite3.IntegrityError)
    def _integrity(e):
        return jsonify({'error': 'Conflict: the request violates a data constraint'}), 409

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
            if request.method == 'OPTIONS':
                return

            endpoint = request.endpoint
            if endpoint is None or endpoint in ('static', 'serve_file'):
                return jsonify({'error': 'Endpoint not found'}), 404

            view_func = app.view_functions.get(endpoint)
            policy = getattr(view_func, '_rbac_policy', None)
            if policy is None:
                return jsonify({'error': 'Access policy undefined (deny-by-default)'}), 403

    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        if request.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
        return response
