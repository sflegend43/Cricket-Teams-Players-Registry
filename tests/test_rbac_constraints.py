import pytest
import os
import sys
import io
import json
import sqlite3
import datetime

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from werkzeug.security import generate_password_hash

import app as flask_app_module
from app import app, get_db
from rbac import hash_token, create_session, public_user, assert_rbac_policies

@pytest.fixture(autouse=True)
def ensure_test_fixtures():
    with get_db() as conn:
        pw_hash = generate_password_hash('manager123')
        # Pakistan Manager
        mgr_pk = conn.execute("SELECT id FROM users WHERE LOWER(teamName) = 'pakistan cricket team'").fetchone()
        if mgr_pk:
            conn.execute('''
                UPDATE users SET email = 'manager@pakistan.com', password = ?, status = 'active', fullname = 'Pakistan Manager'
                WHERE id = ?
            ''', (pw_hash, mgr_pk['id']))
        else:
            conn.execute('''
                INSERT INTO users (email, password, fullname, role, teamName, status)
                VALUES ('manager@pakistan.com', ?, 'Pakistan Manager', 'manager', 'Pakistan Cricket Team', 'active')
            ''', (pw_hash,))

        # India Manager
        mgr_in = conn.execute("SELECT id FROM users WHERE LOWER(teamName) = 'indian cricket team'").fetchone()
        if mgr_in:
            conn.execute('''
                UPDATE users SET email = 'manager@india.com', password = ?, status = 'active', fullname = 'India Manager'
                WHERE id = ?
            ''', (pw_hash, mgr_in['id']))
        else:
            conn.execute('''
                INSERT INTO users (email, password, fullname, role, teamName, status)
                VALUES ('manager@india.com', ?, 'India Manager', 'manager', 'Indian Cricket Team', 'active')
            ''', (pw_hash,))

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def login_as(client, email, password):
    res = client.post('/api/login', json={'email': email, 'password': password})
    assert res.status_code == 200, f"Login failed for {email}: {res.get_json()}"
    return res.get_json()['token']

# ---------------------------------------------------------------------
# 1. Policy Coverage Test & Assert Policies
# ---------------------------------------------------------------------
def test_policy_coverage():
    """Ensure every /api/ endpoint has an explicit @access policy and passes assert_rbac_policies."""
    unprotected = []
    for rule in app.url_map.iter_rules():
        if rule.rule.startswith('/api/'):
            view_func = app.view_functions.get(rule.endpoint)
            policy = getattr(view_func, '_rbac_policy', None)
            if policy is None:
                unprotected.append(f"{rule.rule} ({rule.endpoint})")
    assert not unprotected, f"Routes missing @access policy: {unprotected}"
    assert_rbac_policies(app)

# ---------------------------------------------------------------------
# 2. Unauthenticated Visitors Protected (D1)
# ---------------------------------------------------------------------
def test_unauthenticated_requests_fail_d1(client):
    """Unauthenticated visitors cannot access data GET routes (D1)."""
    assert client.get('/api/players').status_code == 401
    assert client.get('/api/teams').status_code == 401
    assert client.get('/api/series').status_code == 401
    assert client.get('/api/changes').status_code == 401
    assert client.get('/api/stats/overview').status_code == 401
    assert client.get('/api/squads').status_code == 401
    # Unknown endpoints return 404 (deny-by-default doesn't mask 404)
    assert client.get('/api/nonexistent_endpoint_xyz').status_code == 404

# ---------------------------------------------------------------------
# 3. Fan Privileges & Gating (F1, A1, S3)
# ---------------------------------------------------------------------
def test_fan_registration_privilege_escalation(client):
    """Registering with adminKey, isAdmin=1, or role='admin' must always yield role='fan'."""
    email = f"attacker_{datetime.datetime.now().timestamp()}@test.com"
    res = client.post('/api/register', json={
        'fullname': 'Attacker',
        'email': email,
        'password': 'password123',
        'role': 'admin',
        'isAdmin': 1,
        'adminKey': 'CRICKET_ADMIN_2026'
    })
    assert res.status_code == 200

    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        assert user['role'] == 'fan'
        assert user['teamName'] is None

def test_fan_forbidden_mutations(client):
    """Fans are strictly read-only on all domain entities."""
    email = f"fan_{datetime.datetime.now().timestamp()}@test.com"
    client.post('/api/register', json={'fullname': 'Test Fan', 'email': email, 'password': 'password123'})
    token = login_as(client, email, 'password123')
    headers = {'Authorization': f'Bearer {token}'}

    # Mutations forbidden for Fan (403)
    assert client.post('/api/players', json={'playerName': 'P'}, headers=headers).status_code == 403
    assert client.put('/api/players/1', json={'playerName': 'P'}, headers=headers).status_code == 403
    assert client.delete('/api/players/1', headers=headers).status_code == 403
    assert client.post('/api/teams', json={'teamName': 'T', 'country': 'C'}, headers=headers).status_code == 403
    assert client.put('/api/teams/Pakistan', json={'headCoach': 'C'}, headers=headers).status_code == 403
    assert client.delete('/api/teams/Pakistan', headers=headers).status_code == 403
    assert client.post('/api/series', json={'seriesName': 'S'}, headers=headers).status_code == 403
    assert client.put('/api/series/1', json={'seriesName': 'S'}, headers=headers).status_code == 403
    assert client.delete('/api/series/1', headers=headers).status_code == 403
    assert client.get('/api/series/1/squad/own', headers=headers).status_code == 403
    assert client.put('/api/series/1/squad/own', json={'playerIDs': []}, headers=headers).status_code == 403
    assert client.post('/api/series/1/squad/own/submit', json={'playerIDs': []}, headers=headers).status_code == 403
    assert client.get('/api/admin/managers', headers=headers).status_code == 403
    assert client.post('/api/admin/managers/invite', json={'teamName': 'T', 'email': 'x@y.com'}, headers=headers).status_code == 403

def test_profile_update_cannot_escalate_role(client):
    """PUT /api/me rejects role, teamName, status with 400 (B27)."""
    token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {token}'}

    # B27: Sending forbidden fields must be rejected with 400
    res = client.put('/api/me', json={
        'fullname': 'Admin New Name',
        'role': 'fan',
        'teamName': 'Pakistan',
        'status': 'revoked'
    }, headers=headers)
    assert res.status_code == 400
    assert 'cannot be changed' in res.get_json()['error']

    # Valid profile update returns 200
    res2 = client.put('/api/me', json={'fullname': 'System Admin Updated'}, headers=headers)
    assert res2.status_code == 200
    user_data = res2.get_json()['user']
    assert user_data['fullname'] == 'System Admin Updated'
    assert user_data['role'] == 'admin'
    assert user_data['teamName'] is None
    assert user_data['status'] == 'active'

# ---------------------------------------------------------------------
# 4. Manager Isolation & SQL Scoping (B02, B16)
# ---------------------------------------------------------------------
def test_manager_cannot_modify_other_team_players(client):
    """Pakistan manager cannot update or delete Australia's players."""
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    headers = {'Authorization': f'Bearer {mgr_token}'}

    with get_db() as conn:
        aus_player = conn.execute("SELECT playerID, playerName FROM Players WHERE LOWER(teamName) = 'australian cricket team' LIMIT 1").fetchone()

    # Manager attempts to edit Australia player -> 403
    res = client.put(f"/api/players/{aus_player['playerID']}", json={
        'playerName': 'Hacked Name'
    }, headers=headers)
    assert res.status_code == 403

    # Manager attempts to delete Australia player -> 403
    del_res = client.delete(f"/api/players/{aus_player['playerID']}", headers=headers)
    assert del_res.status_code == 403

def test_manager_cannot_reassign_own_player_team(client):
    """Manager modifying own player cannot move them to another team (B16)."""
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    headers = {'Authorization': f'Bearer {mgr_token}'}

    with get_db() as conn:
        pk_player = conn.execute("SELECT playerID FROM Players WHERE LOWER(teamName) = 'pakistan cricket team' LIMIT 1").fetchone()
        pid = pk_player['playerID']

    res = client.put(f"/api/players/{pid}", json={
        'playerName': 'Updated Name',
        'teamName': 'Indian Cricket Team'
    }, headers=headers)
    assert res.status_code == 200

    with get_db() as conn:
        row = conn.execute("SELECT teamName FROM Players WHERE playerID = ?", (pid,)).fetchone()
        assert row['teamName'] == 'Pakistan Cricket Team', "Manager must never be able to reassign team!"

def test_manager_cannot_modify_teams(client):
    """Managers are strictly read-only for Team profiles."""
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    headers = {'Authorization': f'Bearer {mgr_token}'}

    res = client.put('/api/teams/Pakistan Cricket Team', json={'headCoach': 'Rogue Coach'}, headers=headers)
    assert res.status_code == 403
    del_res = client.delete('/api/teams/Pakistan Cricket Team', headers=headers)
    assert del_res.status_code == 403

# ---------------------------------------------------------------------
# 5. Invitation Constraints & Manager Lifecycle (B05, B10, B11, B17, B23)
# ---------------------------------------------------------------------
def test_one_active_manager_and_one_open_invite_per_team(client):
    """Cannot invite for a team with an active manager or an open invite."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {admin_token}'}

    # Pakistan Cricket Team already has active manager -> 409
    res = client.post('/api/admin/managers/invite', json={
        'teamName': 'Pakistan Cricket Team',
        'email': 'new_mgr@pakistan.com'
    }, headers=headers)
    assert res.status_code == 409
    assert 'already has an active manager' in res.get_json()['error']

    # Invite for Australian Cricket Team (no active manager) -> 201 (B23)
    test_email = f"aus_mgr_{int(datetime.datetime.now().timestamp())}@aus.com"
    with get_db() as conn:
        conn.execute("DELETE FROM invitations WHERE LOWER(teamName) = 'australian cricket team'")
        conn.execute("DELETE FROM users WHERE LOWER(teamName) = 'australian cricket team'")

    inv_res = client.post('/api/admin/managers/invite', json={
        'teamName': 'Australian Cricket Team',
        'email': test_email
    }, headers=headers)
    assert inv_res.status_code == 201
    token = inv_res.get_json()['token']

    # Second invite for Australian Cricket Team must fail with 409
    dup_res = client.post('/api/admin/managers/invite', json={
        'teamName': 'Australian Cricket Team',
        'email': 'another_mgr@aus.com'
    }, headers=headers)
    assert dup_res.status_code == 409
    assert 'already has an open invitation' in dup_res.get_json()['error']

    # Validate invitation publicly
    val_res = client.get(f"/api/invitations/{token}")
    assert val_res.status_code == 200
    assert val_res.get_json()['valid'] is True
    assert val_res.get_json()['teamName'] == 'Australian Cricket Team'

    # Register manager using token -> 201 (B23)
    reg_res = client.post('/api/register/manager', json={
        'token': token,
        'fullname': 'Australia Manager',
        'password': 'password123'
    })
    assert reg_res.status_code == 201, f"Manager register failed: {reg_res.get_json()}"
    mgr_data = reg_res.get_json()['user']
    assert mgr_data['role'] == 'manager'
    assert mgr_data['teamName'] == 'Australian Cricket Team'

    # Attempting to reuse the token must fail (400 or 409)
    reuse_res = client.post('/api/register/manager', json={
        'token': token,
        'fullname': 'Fake Australia Manager',
        'password': 'password123'
    })
    assert reuse_res.status_code in (400, 409)

def test_stale_expired_invitation_auto_revoked(client):
    """Expired invitations are auto-revoked when re-inviting for that team (B11)."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {admin_token}'}

    with get_db() as conn:
        conn.execute("DELETE FROM invitations WHERE LOWER(teamName) = 'new zealand cricket team'")
        conn.execute("DELETE FROM users WHERE LOWER(teamName) = 'new zealand cricket team'")
        # Insert expired invitation
        conn.execute('''
            INSERT INTO invitations (tokenHash, teamName, email, createdBy, expiresAt)
            VALUES ('dummy_expired_hash', 'New Zealand Cricket Team', 'old@nz.com', 1, datetime('now', '-1 day'))
        ''')

    # Re-inviting must succeed (201) because stale invite was auto-revoked
    res = client.post('/api/admin/managers/invite', json={
        'teamName': 'New Zealand Cricket Team',
        'email': 'new@nz.com'
    }, headers=headers)
    assert res.status_code == 201

def test_manager_revocation_kills_session(client):
    """Revoking a manager invalidates their sessions immediately."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')

    # Manager can access profile
    notif_res = client.get('/api/me', headers={'Authorization': f'Bearer {mgr_token}'})
    assert notif_res.status_code == 200

    with get_db() as conn:
        mgr = conn.execute("SELECT id FROM users WHERE email = 'manager@pakistan.com'").fetchone()

    # Admin revokes manager
    rev_res = client.post(f"/api/admin/managers/{mgr['id']}/revoke", headers={'Authorization': f'Bearer {admin_token}'})
    assert rev_res.status_code == 200

    # Manager's old token must now be rejected
    rejected_res = client.get('/api/me', headers={'Authorization': f'Bearer {mgr_token}'})
    assert rejected_res.status_code in [401, 403]

    # Reinstate manager for subsequent tests
    reinstate_res = client.post(f"/api/admin/managers/{mgr['id']}/reinstate", headers={'Authorization': f'Bearer {admin_token}'})
    assert reinstate_res.status_code == 200

def test_delete_manager_with_submitted_squads_succeeds(client):
    """Deleting a manager who submitted squads succeeds without FK errors (B05)."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    admin_headers = {'Authorization': f'Bearer {admin_token}'}

    with get_db() as conn:
        # Create a disposable manager for South Africa
        conn.execute("DELETE FROM invitations WHERE LOWER(teamName) = 'south africa'")
        conn.execute("UPDATE SquadSubmission SET submittedBy = NULL WHERE LOWER(teamName) = 'south africa'")
        conn.execute("DELETE FROM sessions WHERE userID IN (SELECT id FROM users WHERE LOWER(teamName) = 'south africa')")
        conn.execute("DELETE FROM users WHERE LOWER(teamName) = 'south africa'")
        conn.execute("INSERT OR IGNORE INTO Team (teamName, country) VALUES ('South Africa', 'South Africa')")

        pw_hash = generate_password_hash('sa123')
        sa_id = conn.execute('''
            INSERT INTO users (fullname, email, password, role, teamName, status)
            VALUES ('SA Manager', 'mgr@sa.com', ?, 'manager', 'South Africa', 'active')
        ''', (pw_hash,)).lastrowid

        # Insert a series and a SquadSubmission referencing this manager
        s_id = conn.execute('''
            INSERT INTO Series (seriesName, seriesType, teamsCount)
            VALUES ('SA Test Tour', 'Bilateral', 2)
        ''').lastrowid
        conn.execute("INSERT INTO SeriesTeams (seriesID, teamName) VALUES (?, 'South Africa')", (s_id,))
        conn.execute('''
            INSERT INTO SquadSubmission (seriesID, teamName, status, submittedBy)
            VALUES (?, 'South Africa', 'final', ?)
        ''', (s_id, sa_id))

    # Admin deletes this manager -> must return 200, no FK crash!
    del_res = client.delete(f"/api/admin/managers/{sa_id}", headers=admin_headers)
    assert del_res.status_code == 200

    with get_db() as conn:
        sub = conn.execute("SELECT submittedBy FROM SquadSubmission WHERE seriesID = ? AND teamName = 'South Africa'", (s_id,)).fetchone()
        assert sub['submittedBy'] is None, "submittedBy must be nulled on manager deletion!"

# ---------------------------------------------------------------------
# 6. Squad Workflow, Integrity & Section 8 Rules (B03, B04, D2, D4)
# ---------------------------------------------------------------------
def test_squad_validation_and_lock_guards(client):
    """Squad operations require valid roster players, min 11 for final, and lock permanently."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    admin_headers = {'Authorization': f'Bearer {admin_token}'}

    res = client.post('/api/series', json={
        'seriesName': 'Asia Champions Trophy 2026',
        'seriesType': 'Bilateral',
        'format': 'Test',
        'season': '2026/27',
        'teams': ['Pakistan Cricket Team', 'Indian Cricket Team']
    }, headers=admin_headers)
    assert res.status_code == 201
    series_id = res.get_json()['seriesID']

    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    mgr_headers = {'Authorization': f'Bearer {mgr_token}'}

    with get_db() as conn:
        pk_pids = [r['playerID'] for r in conn.execute("SELECT playerID FROM Players WHERE LOWER(teamName) = 'pakistan cricket team' LIMIT 15").fetchall()]
        ind_pid = conn.execute("SELECT playerID FROM Players WHERE LOWER(teamName) = 'indian cricket team' LIMIT 1").fetchone()['playerID']

    # 1. Submit with player of another team -> 400
    bad_pids = pk_pids[:10] + [ind_pid]
    fail_other = client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': bad_pids}, headers=mgr_headers)
    assert fail_other.status_code == 400
    assert 'not in your team' in fail_other.get_json()['error']

    # 2. Submit duplicates -> 400
    fail_dup = client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': [pk_pids[0]] * 11}, headers=mgr_headers)
    assert fail_dup.status_code == 400
    assert 'Duplicate' in fail_dup.get_json()['error']

    # 3. Finalize with fewer than 11 players -> 400
    fail_min = client.post(f"/api/series/{series_id}/squad/own/submit", json={'playerIDs': pk_pids[:10]}, headers=mgr_headers)
    assert fail_min.status_code == 400
    assert 'minimum of 11' in fail_min.get_json()['error']

    # 4. Save valid draft -> 200
    draft_res = client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': pk_pids[:12]}, headers=mgr_headers)
    assert draft_res.status_code == 200
    assert draft_res.get_json()['status'] == 'draft'

    # 5. Finalize valid squad -> 200
    final_res = client.post(f"/api/series/{series_id}/squad/own/submit", json={'playerIDs': pk_pids[:12]}, headers=mgr_headers)
    assert final_res.status_code == 200
    assert final_res.get_json()['status'] == 'final'

    # 6. Attempt modifying after final -> 409
    locked_res = client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': pk_pids[:12]}, headers=mgr_headers)
    assert locked_res.status_code == 409

    # 7. Legacy POST route is removed -> 405 (Method Not Allowed)
    leg_res = client.post(f"/api/series/{series_id}/teams/Pakistan Cricket Team/squad",
                          json={'playerIDs': pk_pids[:12]}, headers=mgr_headers)
    assert leg_res.status_code in (404, 405)

def test_squad_section8_ui_flags_and_access(client):
    """Section 8: Select Squad is Manager-only on own team row; Admin and Fan are read-only."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    admin_headers = {'Authorization': f'Bearer {admin_token}'}

    # Create fresh upcoming series with Pakistan and India
    res = client.post('/api/series', json={
        'seriesName': 'Trophy Section 8',
        'seriesType': 'Bilateral',
        'format': 'T20',
        'season': '2026/27',
        'teams': ['Pakistan Cricket Team', 'Indian Cricket Team']
    }, headers=admin_headers)
    assert res.status_code == 201
    series_id = res.get_json()['seriesID']

    mgr_pk_token = login_as(client, 'manager@pakistan.com', 'manager123')
    mgr_in_token = login_as(client, 'manager@india.com', 'manager123')

    # Fan registration & login
    fan_email = f"fan_s8_{datetime.datetime.now().timestamp()}@test.com"
    client.post('/api/register', json={'fullname': 'Fan S8', 'email': fan_email, 'password': 'password123'})
    fan_token = login_as(client, fan_email, 'password123')

    # 1. Admin GET squad/own -> 403
    assert client.get(f"/api/series/{series_id}/squad/own", headers=admin_headers).status_code == 403
    assert client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': []}, headers=admin_headers).status_code == 403

    # 2. Fan GET squad/own -> 403
    assert client.get(f"/api/series/{series_id}/squad/own", headers={'Authorization': f'Bearer {fan_token}'}).status_code == 403

    # 3. Manager Pakistan GET series detail -> canSelectSquad true only on Pakistan row
    pk_detail = client.get(f"/api/series/{series_id}", headers={'Authorization': f'Bearer {mgr_pk_token}'}).get_json()
    pk_team = next(t for t in pk_detail['teams'] if t['teamName'] == 'Pakistan Cricket Team')
    in_team = next(t for t in pk_detail['teams'] if t['teamName'] == 'Indian Cricket Team')
    assert pk_team['canSelectSquad'] is True
    assert in_team['canSelectSquad'] is False

    # 4. Manager India GET series detail -> canSelectSquad true only on India row
    in_detail = client.get(f"/api/series/{series_id}", headers={'Authorization': f'Bearer {mgr_in_token}'}).get_json()
    pk_team_in = next(t for t in in_detail['teams'] if t['teamName'] == 'Pakistan Cricket Team')
    in_team_in = next(t for t in in_detail['teams'] if t['teamName'] == 'Indian Cricket Team')
    assert pk_team_in['canSelectSquad'] is False
    assert in_team_in['canSelectSquad'] is True

    # 5. Admin GET series detail -> canSelectSquad is FALSE on every row
    adm_detail = client.get(f"/api/series/{series_id}", headers=admin_headers).get_json()
    for t in adm_detail['teams']:
        assert t['canSelectSquad'] is False

    # 6. Fan GET series detail -> canSelectSquad is FALSE on every row
    fan_detail = client.get(f"/api/series/{series_id}", headers={'Authorization': f'Bearer {fan_token}'}).get_json()
    for t in fan_detail['teams']:
        assert t['canSelectSquad'] is False

# ---------------------------------------------------------------------
# 7. Series Status Lifecycle & Terminal State (B08, B09) - DECOMMISSIONED
# ---------------------------------------------------------------------
@pytest.mark.skip(reason="Series status decommissioned and removed from DB per user request")
def test_series_status_transitions_and_terminal(client):
    """Allowed transitions: upcoming -> running -> finished only. Finished is terminal."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {admin_token}'}

    res = client.post('/api/series', json={
        'seriesName': 'Transition Series',
        'teams': ['Pakistan Cricket Team', 'Indian Cricket Team']
    }, headers=headers)
    series_id = res.get_json()['seriesID']

    # 1. upcoming -> finished is ILLEGAL (cannot skip running) -> 409
    res_skip = client.put(f"/api/series/{series_id}/status", json={'status': 'finished'}, headers=headers)
    assert res_skip.status_code == 409

    # 2. finalize squads to allow starting
    with get_db() as conn:
        conn.execute("UPDATE SquadSubmission SET status = 'final' WHERE seriesID = ?", (series_id,))

    # 3. upcoming -> running -> 200
    res_run = client.put(f"/api/series/{series_id}/status", json={'status': 'running'}, headers=headers)
    assert res_run.status_code == 200

    # 4. running -> upcoming is ILLEGAL (cannot revert) -> 409
    res_rev = client.put(f"/api/series/{series_id}/status", json={'status': 'upcoming'}, headers=headers)
    assert res_rev.status_code == 409

    # 5. running -> finished -> 200
    res_fin = client.put(f"/api/series/{series_id}/status", json={'status': 'finished'}, headers=headers)
    assert res_fin.status_code == 200

    # 6. finished is terminal -> finished -> running fails (409)
    res_term = client.put(f"/api/series/{series_id}/status", json={'status': 'running'}, headers=headers)
    assert res_term.status_code == 409

# ---------------------------------------------------------------------
# 8. Real-Time Outbox & Change Log Scoping (B06, B07)
# ---------------------------------------------------------------------
def test_change_log_propagation_and_draft_scoping(client):
    """Mutations write to change_log. Draft squad events are hidden from rival managers (B06, B07)."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    admin_headers = {'Authorization': f'Bearer {admin_token}'}

    with get_db() as conn:
        r = conn.execute("SELECT MAX(seq) as m FROM change_log").fetchone()
        start_seq = r['m'] or 0

    # Series creation writes to change_log
    res = client.post('/api/series', json={
        'seriesName': 'Log Series',
        'teams': ['Pakistan Cricket Team', 'Indian Cricket Team']
    }, headers=admin_headers)
    series_id = res.get_json()['seriesID']

    with get_db() as conn:
        r = conn.execute("SELECT MAX(seq) as m FROM change_log").fetchone()
        after_series_seq = r['m']
        assert after_series_seq > start_seq

    # Pakistan manager saves a draft squad
    mgr_pk_token = login_as(client, 'manager@pakistan.com', 'manager123')
    with get_db() as conn:
        pk_pids = [r['playerID'] for r in conn.execute("SELECT playerID FROM Players WHERE LOWER(teamName) = 'pakistan cricket team' LIMIT 5").fetchall()]

    client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': pk_pids},
               headers={'Authorization': f'Bearer {mgr_pk_token}'})

    # Rival manager (India) polls /api/changes -> must NOT see Pakistan's draft event!
    mgr_in_token = login_as(client, 'manager@india.com', 'manager123')
    in_changes = client.get(f"/api/changes?since={after_series_seq}",
                            headers={'Authorization': f'Bearer {mgr_in_token}'}).get_json()
    pk_draft_events = [e for e in in_changes if e['entity'] == 'squads' and 'Pakistan' in e['key']]
    assert len(pk_draft_events) == 0, "Rival manager must not receive draft squad change events!"

# ---------------------------------------------------------------------
# 9. No Sensitive Data Leakage
# ---------------------------------------------------------------------
def test_no_sensitive_leakage(client):
    """Responses must never include password, tokenHash, or internal secrets."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {admin_token}'}

    res = client.get('/api/teams', headers=headers)
    assert 'password' not in res.get_data(as_text=True).lower()
    assert 'tokenhash' not in res.get_data(as_text=True).lower()

    mgr_res = client.get('/api/admin/managers', headers=headers)
    assert mgr_res.status_code == 200
    data_text = mgr_res.get_data(as_text=True)
    assert 'password' not in data_text.lower()
    assert 'tokenhash' not in data_text.lower()
