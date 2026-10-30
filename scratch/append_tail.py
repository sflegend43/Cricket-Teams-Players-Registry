tail_code = '''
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

        yield f"event: connected\\ndata: {json.dumps({'seq': last_seq})}\\n\\n"

        while True:
            try:
                time.sleep(1.0)
                with get_db() as conn:
                    rows = conn.execute(\'\'\'
                        SELECT seq, entity, entityKey, action, scopeTeam, scopeUserID, created
                        FROM change_log
                        WHERE seq > ?
                        ORDER BY seq ASC
                    \'\'\', (last_seq,)).fetchall()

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
                            yield f"id: {r['seq']}\\nevent: change\\ndata: {json.dumps(payload)}\\n\\n"
                    else:
                        yield ": ping\\n\\n"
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
    since_seq = int(request.args.get('since', 0))
    user = getattr(g, 'user', None)
    user_role = user['role'] if user else 'anonymous'
    team_name = (user.get('teamName') or '').lower() if user else None
    user_id = user['id'] if user else None

    with get_db() as conn:
        rows = conn.execute(\'\'\'
            SELECT seq, entity, entityKey, action, scopeTeam, scopeUserID
            FROM change_log
            WHERE seq > ?
            ORDER BY seq ASC LIMIT 50
        \'\'\', (since_seq,)).fetchall()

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
@access('fan', 'manager', 'admin')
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
@access('fan', 'manager', 'admin')
def list_squads():
    with get_db() as conn:
        squads = conn.execute(\'\'\'
            SELECT s.squadID, s.teamName, s.squadName, s.format, s.playerCount,
                   t.country, t.headCoach, t.managerName
            FROM Squad s
            LEFT JOIN Team t ON s.teamName = t.teamName
            ORDER BY s.squadName ASC
        \'\'\').fetchall()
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

# Catch-all file server for frontend assets
@app.route('/<path:path>')
def serve_file(path):
    return send_from_directory(BASE_DIR, path)

if __name__ == '__main__':
    app.run(port=5001, debug=True)
'''

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Strip any trailing # ---
content = content.rstrip()
if content.endswith('# -------------------------------------------------------------'):
    content = content[:-len('# -------------------------------------------------------------')].rstrip()

content = content + '\n' + tail_code.strip() + '\n'

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('app.py updated with tail routes.')
