import os

def patch_app():
    with open('app.py', 'r') as f:
        content = f.read()

    # DB Schema
    if 'managerName TEXT' not in content:
        content = content.replace('headCoach TEXT\n            );', 'headCoach TEXT,\n                managerName TEXT\n            );')
    if 'playerPic TEXT' not in content:
        content = content.replace('teamName TEXT,\n                matchesPlayed', 'teamName TEXT,\n                playerPic TEXT,\n                matchesPlayed')

    # Team POST/PUT
    if 'data.get(\'managerName\'' not in content:
        content = content.replace(
            'conn.execute("INSERT INTO Team (teamName, country, headCoach) VALUES (?, ?, ?)",\n                         (data[\'teamName\'], data[\'country\'], data[\'headCoach\']))',
            'conn.execute("INSERT INTO Team (teamName, country, headCoach, managerName) VALUES (?, ?, ?, ?)",\n                         (data[\'teamName\'], data[\'country\'], data[\'headCoach\'], data.get(\'managerName\', \'\')))'
        )
        content = content.replace(
            'conn.execute("UPDATE Team SET country=?, headCoach=? WHERE teamName=?", (data[\'country\'], data[\'headCoach\'], name))',
            'conn.execute("UPDATE Team SET country=?, headCoach=?, managerName=? WHERE teamName=?", (data[\'country\'], data[\'headCoach\'], data.get(\'managerName\', \'\'), name))'
        )

    # Player POST
    if 'data.get(\'playerPic\'' not in content:
        content = content.replace(
            'conn.execute("INSERT INTO Players (playerID, playerName, playerDOB, playerNationality, playerRole, teamName) VALUES (?, ?, ?, ?, ?, ?)",\n                         (pid, data[\'playerName\'], data[\'playerDOB\'], data[\'playerNationality\'], data[\'playerRole\'], data[\'teamName\']))',
            'conn.execute("INSERT INTO Players (playerID, playerName, playerDOB, playerNationality, playerRole, teamName, playerPic) VALUES (?, ?, ?, ?, ?, ?, ?)",\n                         (pid, data[\'playerName\'], data[\'playerDOB\'], data[\'playerNationality\'], data[\'playerRole\'], data[\'teamName\'], data.get(\'playerPic\', \'dummy.png\')))'
        )
        
        old_admin_put = '''            if user['role'] == 'Admin':
                conn.execute("UPDATE Players SET playerName=?, playerDOB=?, playerNationality=?, playerRole=?, teamName=? WHERE playerID=?",
                             (data.get('playerName', player['playerName']), data.get('playerDOB', player['playerDOB']), 
                              data.get('playerNationality', player['playerNationality']), data.get('playerRole', player['playerRole']), 
                              data.get('teamName', player['teamName']), pid))'''
        new_admin_put = '''            if user['role'] == 'Admin':
                conn.execute("UPDATE Players SET playerName=?, playerDOB=?, playerNationality=?, playerRole=?, teamName=?, playerPic=? WHERE playerID=?",
                             (data.get('playerName', player['playerName']), data.get('playerDOB', player['playerDOB']), 
                              data.get('playerNationality', player['playerNationality']), data.get('playerRole', player['playerRole']), 
                              data.get('teamName', player['teamName']), data.get('playerPic', player.get('playerPic', 'dummy.png')), pid))'''
        content = content.replace(old_admin_put, new_admin_put)
        
        old_mgr_put = '''            elif user['role'] == 'TeamManager':
                if user['managedTeam'] != player['teamName']: return jsonify({'error': 'Unauthorized'}), 403
                conn.execute("UPDATE Players SET matchesPlayed=?, runsScored=?, wicketsTaken=? WHERE playerID=?",
                             (data.get('matchesPlayed', player['matchesPlayed']), data.get('runsScored', player['runsScored']), 
                              data.get('wicketsTaken', player['wicketsTaken']), pid))'''
        new_mgr_put = '''            elif user['role'] == 'TeamManager':
                if user['managedTeam'] != player['teamName']: return jsonify({'error': 'Unauthorized'}), 403
                conn.execute("UPDATE Players SET matchesPlayed=?, runsScored=?, wicketsTaken=?, playerName=?, playerDOB=?, playerNationality=?, playerRole=?, playerPic=? WHERE playerID=?",
                             (data.get('matchesPlayed', player['matchesPlayed']), data.get('runsScored', player['runsScored']), 
                              data.get('wicketsTaken', player['wicketsTaken']), data.get('playerName', player['playerName']), data.get('playerDOB', player['playerDOB']), data.get('playerNationality', player['playerNationality']), data.get('playerRole', player['playerRole']), data.get('playerPic', player.get('playerPic', 'dummy.png')), pid))'''
        content = content.replace(old_mgr_put, new_mgr_put)

    with open('app.py', 'w') as f:
        f.write(content)

def patch_teams_html():
    with open('teams.html', 'r', encoding='utf-8') as f:
        thtml = f.read()

    if 'id="t-manager"' not in thtml:
        thtml = thtml.replace(
            '<div><label>Coach</label><input type="text" id="t-coach" class="form-control"></div>',
            '<div><label>Coach</label><input type="text" id="t-coach" class="form-control"></div>\n                <div><label>Manager</label><input type="text" id="t-manager" class="form-control"></div>'
        )
    if '<th>Manager</th>' not in thtml:
        thtml = thtml.replace(
            '<tr><th>Team Name</th><th>Country</th><th>Coach</th><th class="admin-only">Actions</th></tr>',
            '<tr><th>Team Name</th><th>Country</th><th>Coach</th><th>Manager</th><th>Actions</th></tr>'
        )
    if 'id="roster-section"' not in thtml:
        roster_html = '''
        <section class="glass-card" id="roster-section" style="display:none; margin-top: 2rem;">
            <h2>Team Roster: <span id="roster-team-name"></span></h2>
            <div class="table-scroll">
                <table>
                    <thead>
                        <tr><th>Pic</th><th>Name</th><th>Role</th></tr>
                    </thead>
                    <tbody id="roster-tbody"></tbody>
                </table>
            </div>
        </section>
    </div>'''
        thtml = thtml.replace('    </div>\n\n    <script src="teams.js"></script>', roster_html + '\n\n    <script src="teams.js"></script>')

    with open('teams.html', 'w', encoding='utf-8') as f:
        f.write(thtml)

def patch_teams_js():
    with open('teams.js', 'r', encoding='utf-8') as f:
        tjs = f.read()

    if 'managerName:' not in tjs:
        tjs = tjs.replace("headCoach: document.getElementById('t-coach').value", "headCoach: document.getElementById('t-coach').value,\n        managerName: document.getElementById('t-manager').value")
    
    if 'viewRoster' not in tjs:
        old_row = '''            <tr>
                <td>${t.teamName}</td>
                <td>${t.country}</td>
                <td>${t.headCoach}</td>
                <td class="admin-only" style="display: ${user.role === 'Admin' ? 'table-cell' : 'none'}">
                    <button onclick="deleteTeam('${t.teamName}')" class="btn btn-danger" style="background: red; padding: 5px; border-radius: 5px; color: white; cursor: pointer;">Delete</button>
                </td>
            </tr>'''
        new_row = '''            <tr>
                <td>${t.teamName}</td>
                <td>${t.country}</td>
                <td>${t.headCoach || ''}</td>
                <td>${t.managerName || ''}</td>
                <td>
                    <button onclick="viewRoster('${t.teamName}')" style="background:var(--primary); color:white; padding:5px; border-radius:5px; border:none; cursor:pointer;">View Roster</button>
                    ${user.role === 'Admin' ? `<button onclick="deleteTeam('${t.teamName}')" style="background:red; color:white; padding:5px; border-radius:5px; border:none; cursor:pointer;">Delete</button>` : ''}
                </td>
            </tr>'''
        tjs = tjs.replace(old_row, new_row)
        
        tjs += '''
async function viewRoster(teamName) {
    const user = getUser();
    const res = await fetch('/api/players', { headers: { 'Authorization': 'Bearer ' + user.token } });
    if(res.ok) {
        const players = await res.json();
        const roster = players.filter(p => p.teamName === teamName);
        document.getElementById('roster-section').style.display = 'block';
        document.getElementById('roster-team-name').textContent = teamName;
        document.getElementById('roster-tbody').innerHTML = roster.map(p => `
            <tr>
                <td><img src="${p.playerPic || 'dummy.png'}" width="40" height="40" style="border-radius:50%; object-fit:cover;"></td>
                <td>${p.playerName}</td>
                <td>${p.playerRole}</td>
            </tr>
        `).join('');
    }
}
'''
    with open('teams.js', 'w', encoding='utf-8') as f:
        f.write(tjs)

def patch_players_html():
    with open('players.html', 'r', encoding='utf-8') as f:
        phtml = f.read()

    if 'id="p-pic"' not in phtml:
        phtml = phtml.replace(
            '<div><label>Team</label><input type="text" id="p-team" required class="form-control"></div>',
            '<div><label>Team</label><input type="text" id="p-team" required class="form-control"></div>\n                <div><label>Pic URL</label><input type="text" id="p-pic" class="form-control"></div>'
        )
    if '<th>Pic</th>' not in phtml:
        phtml = phtml.replace(
            '<tr><th>Name</th><th>Role</th><th>Team</th><th>M</th><th>R</th><th>W</th><th>Actions</th></tr>',
            '<tr><th>Pic</th><th>Name</th><th>Role</th><th class="stats-col">Team</th><th class="stats-col">M</th><th class="stats-col">R</th><th class="stats-col">W</th><th class="admin-only">Actions</th></tr>'
        )
    if 'id="edit-pic"' not in phtml:
        old_stats_form = '''            <h2 style="color:var(--gold);">Update Stats (<span id="editing-player-name"></span>)</h2>
            <form id="update-stats-form" style="display: flex; gap: 1rem; align-items: end;">
                <input type="hidden" id="edit-p-id">
                <div><label>Matches</label><input type="number" id="edit-matches" class="form-control"></div>
                <div><label>Runs</label><input type="number" id="edit-runs" class="form-control"></div>
                <div><label>Wickets</label><input type="number" id="edit-wickets" class="form-control"></div>
                <button type="submit" class="btn" style="background:var(--gold); color:#000;">Save Stats</button>'''
        new_stats_form = '''            <h2 style="color:var(--gold);">Edit Player (<span id="editing-player-name"></span>)</h2>
            <form id="update-stats-form" style="display: flex; gap: 1rem; align-items: end; flex-wrap: wrap;">
                <input type="hidden" id="edit-p-id">
                <div><label>Name</label><input type="text" id="edit-name" class="form-control"></div>
                <div><label>Pic</label><input type="text" id="edit-pic" class="form-control"></div>
                <div><label>Role</label><input type="text" id="edit-role" class="form-control"></div>
                <div class="mgr-only stats-col"><label>Matches</label><input type="number" id="edit-matches" class="form-control"></div>
                <div class="mgr-only stats-col"><label>Runs</label><input type="number" id="edit-runs" class="form-control"></div>
                <div class="mgr-only stats-col"><label>Wickets</label><input type="number" id="edit-wickets" class="form-control"></div>
                <button type="submit" class="btn" style="background:var(--gold); color:#000;">Save Changes</button>'''
        phtml = phtml.replace(old_stats_form, new_stats_form)

    with open('players.html', 'w', encoding='utf-8') as f:
        f.write(phtml)

def patch_players_js():
    with open('players.js', 'r', encoding='utf-8') as f:
        pjs = f.read()

    if '.stats-col' not in pjs:
        pjs = pjs.replace('''    if (!user || user.role !== 'Admin') {
        document.querySelectorAll('.admin-only').forEach(e => e.style.display = 'none');
    }''', '''    if (!user || user.role === 'Fan') {
        document.querySelectorAll('.admin-only').forEach(e => e.style.display = 'none');
        document.querySelectorAll('.stats-col').forEach(e => e.style.display = 'none');
    }
    if (user && user.role === 'Admin') {
        document.querySelectorAll('.mgr-only').forEach(e => e.style.display = 'none');
    }''')
    
    if 'playerPic: document.getElementById(\'p-pic\').value' not in pjs:
        pjs = pjs.replace("teamName: document.getElementById('p-team').value", "teamName: document.getElementById('p-team').value,\n        playerPic: document.getElementById('p-pic').value")

    if 'edit-name' not in pjs:
        old_actions = '''            if (user.role === 'Admin') {
                actions += `<button onclick="deletePlayer('${p.playerID}')" style="background:red; color:white; border:none; padding:5px; border-radius:3px; cursor:pointer;">Delete</button> `;
            }
            if (user.role === 'TeamManager' && user.managedTeam === p.teamName) {
                actions += `<button onclick="openStatsForm('${p.playerID}', '${p.playerName}', ${p.matchesPlayed}, ${p.runsScored}, ${p.wicketsTaken})" style="background:var(--gold); color:black; border:none; padding:5px; border-radius:3px; cursor:pointer;">Update Stats</button>`;
            }'''
        new_actions = '''            if (user.role === 'Admin' || (user.role === 'TeamManager' && user.managedTeam === p.teamName)) {
                actions += `<button onclick="openStatsForm('${p.playerID}', '${p.playerName}', '${p.playerPic}', '${p.playerRole}', ${p.matchesPlayed}, ${p.runsScored}, ${p.wicketsTaken})" style="background:var(--gold); color:black; border:none; padding:5px; border-radius:3px; cursor:pointer;">Edit</button> `;
            }
            if (user.role === 'Admin') {
                actions += `<button onclick="deletePlayer('${p.playerID}')" style="background:red; color:white; border:none; padding:5px; border-radius:3px; cursor:pointer;">Delete</button>`;
            }'''
        pjs = pjs.replace(old_actions, new_actions)

        old_row = '''            <tr>
                <td>${p.playerName}</td>
                <td>${p.playerRole}</td>
                <td>${p.teamName}</td>
                <td>${p.matchesPlayed}</td>
                <td>${p.runsScored}</td>
                <td>${p.wicketsTaken}</td>
                <td>${actions}</td>
            </tr>'''
        new_row = '''            <tr>
                <td><img src="${p.playerPic && p.playerPic !== 'undefined' ? p.playerPic : 'dummy.png'}" width="40" height="40" style="border-radius:50%; object-fit:cover;"></td>
                <td>${p.playerName}</td>
                <td>${p.playerRole}</td>
                <td class="stats-col">${p.teamName}</td>
                <td class="stats-col">${p.matchesPlayed}</td>
                <td class="stats-col">${p.runsScored}</td>
                <td class="stats-col">${p.wicketsTaken}</td>
                <td class="admin-only">${actions}</td>
            </tr>'''
        pjs = pjs.replace(old_row, new_row)

        old_open = '''function openStatsForm(id, name, m, r, w) {
    document.getElementById('stats-form-container').style.display = 'block';
    document.getElementById('editing-player-name').textContent = name;
    document.getElementById('edit-p-id').value = id;
    document.getElementById('edit-matches').value = m;
    document.getElementById('edit-runs').value = r;
    document.getElementById('edit-wickets').value = w;
}'''
        new_open = '''function openStatsForm(id, name, pic, role, m, r, w) {
    document.getElementById('stats-form-container').style.display = 'block';
    document.getElementById('editing-player-name').textContent = name;
    document.getElementById('edit-p-id').value = id;
    document.getElementById('edit-name').value = name;
    document.getElementById('edit-pic').value = pic !== 'null' && pic !== 'undefined' ? pic : '';
    document.getElementById('edit-role').value = role;
    document.getElementById('edit-matches').value = m;
    document.getElementById('edit-runs').value = r;
    document.getElementById('edit-wickets').value = w;
}'''
        pjs = pjs.replace(old_open, new_open)

        old_payload = '''    const payload = {
        matchesPlayed: parseInt(document.getElementById('edit-matches').value),
        runsScored: parseInt(document.getElementById('edit-runs').value),
        wicketsTaken: parseInt(document.getElementById('edit-wickets').value)
    };'''
        new_payload = '''    const payload = {
        playerName: document.getElementById('edit-name').value,
        playerPic: document.getElementById('edit-pic').value,
        playerRole: document.getElementById('edit-role').value,
        matchesPlayed: parseInt(document.getElementById('edit-matches').value) || 0,
        runsScored: parseInt(document.getElementById('edit-runs').value) || 0,
        wicketsTaken: parseInt(document.getElementById('edit-wickets').value) || 0
    };'''
        pjs = pjs.replace(old_payload, new_payload)

    with open('players.js', 'w', encoding='utf-8') as f:
        f.write(pjs)


if __name__ == '__main__':
    try: patch_app()
    except Exception as e: print("Failed app", e)
    
    try: patch_teams_html()
    except Exception as e: print("Failed teams html", e)
    
    try: patch_teams_js()
    except Exception as e: print("Failed teams js", e)
    
    try: patch_players_html()
    except Exception as e: print("Failed players html", e)
    
    try: patch_players_js()
    except Exception as e: print("Failed players js", e)
    print("Done")
