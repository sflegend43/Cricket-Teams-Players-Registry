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

from PIL import Image
from werkzeug.security import generate_password_hash

import app as flask_app_module
from app import app, get_db
from rbac import hash_token, create_session, public_user

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def test_db():
    conn = get_db()
    yield conn
    conn.close()

def login_as(client, email, password):
    res = client.post('/api/login', json={'email': email, 'password': password})
    assert res.status_code == 200, f"Login failed for {email}: {res.get_json()}"
    return res.get_json()['token']

# 1. Policy Coverage Test
def test_policy_coverage():
    """Ensure every /api/ endpoint in app.url_map has an explicit @access decorator."""
    unprotected = []
    for rule in app.url_map.iter_rules():
        if rule.rule.startswith('/api/'):
            view_func = app.view_functions.get(rule.endpoint)
            policy = getattr(view_func, '_rbac_policy', None)
            if policy is None:
                unprotected.append(f"{rule.rule} ({rule.endpoint})")
    assert not unprotected, f"Routes missing @access policy: {unprotected}"

# 2. Escalation Attempts (F1, A1, S3)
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

def test_profile_update_cannot_escalate_role(client):
    """PUT /api/me cannot alter role, teamName, or status."""
    token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {token}'}

    res = client.put('/api/me', json={
        'fullname': 'Admin New Name',
        'role': 'fan',
        'teamName': 'Pakistan',
        'status': 'revoked'
    }, headers=headers)
    assert res.status_code == 200
    user_data = res.get_json()['user']
    assert user_data['fullname'] == 'Admin New Name'
    assert user_data['role'] == 'admin'
    assert user_data['teamName'] is None
    assert user_data['status'] == 'active'
    # Restore admin name
    client.put('/api/me', json={'fullname': 'System Admin'}, headers=headers)

# 3. Manager Isolation (M2, M3)
def test_manager_cannot_modify_other_team_players(client):
    """Pakistan manager cannot update or delete Australia's players."""
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    headers = {'Authorization': f'Bearer {mgr_token}'}

    with get_db() as conn:
        aus_player = conn.execute("SELECT playerID, playerName FROM Players WHERE LOWER(teamName) = 'australian cricket team' LIMIT 1").fetchone()

    # Manager attempts to edit Australia player
    res = client.put(f"/api/players/{aus_player['playerID']}", json={
        'playerName': 'Hacked Name'
    }, headers=headers)
    assert res.status_code == 403

    # Manager attempts to delete Australia player
    del_res = client.delete(f"/api/players/{aus_player['playerID']}", headers=headers)
    assert del_res.status_code == 403

def test_manager_cannot_modify_teams(client):
    """Managers are strictly read-only for Team profiles, even for their own team."""
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    headers = {'Authorization': f'Bearer {mgr_token}'}

    # Attempt to edit Pakistan team
    res = client.put('/api/teams/Pakistan Cricket Team', json={
        'headCoach': 'Rogue Coach'
    }, headers=headers)
    assert res.status_code == 403

    # Attempt to delete
    del_res = client.delete('/api/teams/Pakistan Cricket Team', headers=headers)
    assert del_res.status_code == 403

# 4. Invitation Constraints (A3, M1)
def test_one_active_manager_and_one_open_invite_per_team(client):
    """Cannot invite for a team with an active manager or an open invite."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    headers = {'Authorization': f'Bearer {admin_token}'}

    # Pakistan Cricket Team already has active manager
    res = client.post('/api/admin/managers/invite', json={
        'teamName': 'Pakistan Cricket Team',
        'email': 'new_mgr@pakistan.com'
    }, headers=headers)
    assert res.status_code == 409
    assert 'already has an active manager' in res.get_json()['error']

    # Invite for Australian Cricket Team (no active manager)
    test_email = f"aus_mgr_{int(datetime.datetime.now().timestamp())}@aus.com"
    with get_db() as conn:
        # Ensure no open invite or existing manager for Australian Cricket Team
        conn.execute("DELETE FROM invitations WHERE LOWER(teamName) = 'australian cricket team'")
        conn.execute("DELETE FROM users WHERE LOWER(teamName) = 'australian cricket team'")

    inv_res = client.post('/api/admin/managers/invite', json={
        'teamName': 'Australian Cricket Team',
        'email': test_email
    }, headers=headers)
    assert inv_res.status_code == 200
    token = inv_res.get_json()['token']

    # Second invite for Australian Cricket Team must fail with 409
    dup_res = client.post('/api/admin/managers/invite', json={
        'teamName': 'Australian Cricket Team',
        'email': 'another_mgr@aus.com'
    }, headers=headers)
    assert dup_res.status_code == 409
    assert 'already has a pending invitation' in dup_res.get_json()['error']

    # Validate invitation publicly
    val_res = client.get(f"/api/invitations/{token}")
    assert val_res.status_code == 200
    assert val_res.get_json()['valid'] is True
    assert val_res.get_json()['teamName'] == 'Australian Cricket Team'

    # Register manager using token
    reg_res = client.post('/api/register/manager', json={
        'token': token,
        'fullname': 'Australia Manager',
        'password': 'password123'
    })
    assert reg_res.status_code == 200, f"Manager register failed: {reg_res.get_json()}"
    mgr_data = reg_res.get_json()['user']
    assert mgr_data['role'] == 'manager'
    assert mgr_data['teamName'] == 'Australian Cricket Team'

    # Attempting to reuse the token must fail (410)
    reuse_res = client.post('/api/register/manager', json={
        'token': token,
        'fullname': 'Fake Australia Manager',
        'password': 'password123'
    })
    assert reuse_res.status_code == 410

# 5. Revocation & Session Security
def test_manager_revocation_kills_session(client):
    """Revoking a manager invalidates their sessions immediately."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')

    # Manager can access own notifications
    notif_res = client.get('/api/notifications', headers={'Authorization': f'Bearer {mgr_token}'})
    assert notif_res.status_code == 200

    # Get Pakistan manager ID
    with get_db() as conn:
        mgr = conn.execute("SELECT id FROM users WHERE email = 'manager@pakistan.com'").fetchone()

    # Admin revokes manager
    rev_res = client.post(f"/api/admin/managers/{mgr['id']}/revoke", headers={'Authorization': f'Bearer {admin_token}'})
    assert rev_res.status_code == 200

    # Manager's old token must now be rejected
    rejected_res = client.get('/api/notifications', headers={'Authorization': f'Bearer {mgr_token}'})
    assert rejected_res.status_code in [401, 403]

    # Reinstate manager for next tests
    reinstate_res = client.post(f"/api/admin/managers/{mgr['id']}/reinstate", headers={'Authorization': f'Bearer {admin_token}'})
    assert reinstate_res.status_code == 200

# 6. Squad Workflow & Series Lifecycle (A5, A6, M4)
def test_series_lifecycle_and_squad_lock(client):
    """Series cannot transition upcoming -> running until all squads are final."""
    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    admin_headers = {'Authorization': f'Bearer {admin_token}'}

    # Admin creates new series with Pakistan Cricket Team and Indian Cricket Team
    res = client.post('/api/series', json={
        'seriesName': 'Asia Champions Trophy 2026',
        'seriesType': 'Bilateral',
        'format': 'Test',
        'season': '2026/27',
        'teams': ['Pakistan Cricket Team', 'Indian Cricket Team']
    }, headers=admin_headers)
    assert res.status_code == 200
    series_id = res.get_json()['seriesID']

    # Check that SquadSubmission rows were initialized to 'pending'
    with get_db() as conn:
        subs = conn.execute("SELECT teamName, status FROM SquadSubmission WHERE seriesID = ?", (series_id,)).fetchall()
        sub_dict = {r['teamName']: r['status'] for r in subs}
        assert sub_dict.get('Pakistan Cricket Team') == 'pending'
        assert sub_dict.get('Indian Cricket Team') == 'pending'

    # Attempt to start the series before squads are finalized: MUST FAIL WITH 409
    start_fail = client.put(f"/api/series/{series_id}/status", json={'status': 'running'}, headers=admin_headers)
    assert start_fail.status_code == 409
    assert 'The following teams have not finalized their squads' in start_fail.get_json()['error']

    # Manager of Pakistan Cricket Team submits squad
    mgr_token = login_as(client, 'manager@pakistan.com', 'manager123')
    mgr_headers = {'Authorization': f'Bearer {mgr_token}'}

    with get_db() as conn:
        pids = [r['playerID'] for r in conn.execute("SELECT playerID FROM Players WHERE LOWER(teamName) = 'pakistan cricket team' LIMIT 15").fetchall()]

    assert len(pids) >= 11, f"Expected at least 11 players, found {len(pids)}"

    # Save draft
    draft_res = client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': pids}, headers=mgr_headers)
    assert draft_res.status_code == 200
    assert draft_res.get_json()['status'] == 'draft'

    # Finalize squad
    final_res = client.post(f"/api/series/{series_id}/squad/own/submit", json={'playerIDs': pids}, headers=mgr_headers)
    assert final_res.status_code == 200
    assert final_res.get_json()['status'] == 'final'

    # Try modifying after final: MUST BE LOCKED (409)
    locked_res = client.put(f"/api/series/{series_id}/squad/own", json={'playerIDs': pids}, headers=mgr_headers)
    assert locked_res.status_code == 409

    # Finalize Indian Cricket Team's squad as well (simulate)
    with get_db() as conn:
        conn.execute("UPDATE SquadSubmission SET status = 'final' WHERE seriesID = ? AND teamName = 'Indian Cricket Team'", (series_id,))

    # Now transition to running: MUST SUCCEED
    start_ok = client.put(f"/api/series/{series_id}/status", json={'status': 'running'}, headers=admin_headers)
    assert start_ok.status_code == 200
    assert start_ok.get_json()['status'] == 'running'

# 7. No Sensitive Data Leakage
def test_no_sensitive_leakage(client):
    """Responses must never include password, tokenHash, or internal secrets."""
    res = client.get('/api/teams')
    assert 'password' not in res.get_data(as_text=True).lower()
    assert 'tokenhash' not in res.get_data(as_text=True).lower()

    admin_token = login_as(client, 'admin@cricket.com', 'admin123')
    mgr_res = client.get('/api/admin/managers', headers={'Authorization': f'Bearer {admin_token}'})
    assert mgr_res.status_code == 200
    data_text = mgr_res.get_data(as_text=True)
    assert 'password' not in data_text.lower()
    assert 'tokenhash' not in data_text.lower()
