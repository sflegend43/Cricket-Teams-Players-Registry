// teams.js
function getUser() { return JSON.parse(localStorage.getItem('cricketUser') || 'null'); }
function logout() { localStorage.removeItem('cricketUser'); window.location.href = 'login.html'; }

document.addEventListener('DOMContentLoaded', () => {
    const user = getUser();
    if (!user || user.role !== 'Admin') {
        document.querySelectorAll('.admin-only').forEach(e => e.style.display = 'none');
    }
    loadTeams();

    const form = document.getElementById('add-team-form');
    if(form) form.addEventListener('submit', addTeam);
});

async function loadTeams() {
    const user = getUser();
    const res = await fetch('/api/teams', { headers: { 'Authorization': 'Bearer ' + user.token } });
    if(res.ok) {
        const teams = await res.json();
        const tb = document.getElementById('teams-tbody');
        tb.innerHTML = teams.map(t => `
            <tr>
                <td>${t.teamName}</td>
                <td>${t.country}</td>
                <td>${t.headCoach || ''}</td>
                <td>${t.managerName || ''}</td>
                <td>
                    <button onclick="viewRoster('${t.teamName}')" style="background:var(--primary); color:white; padding:5px; border-radius:5px; border:none; cursor:pointer;">View Roster</button>
                    ${user.role === 'Admin' ? `<button onclick="deleteTeam('${t.teamName}')" style="background:red; color:white; padding:5px; border-radius:5px; border:none; cursor:pointer;">Delete</button>` : ''}
                </td>
            </tr>
        `).join('');
    }
}

async function addTeam(e) {
    e.preventDefault();
    const user = getUser();
    const payload = {
        teamName: document.getElementById('t-name').value,
        country: document.getElementById('t-country').value,
        headCoach: document.getElementById('t-coach').value,
        managerName: document.getElementById('t-manager').value
    };
    const res = await fetch('/api/teams', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + user.token },
        body: JSON.stringify(payload)
    });
    if(res.ok) {
        alert('Team added');
        loadTeams();
    } else alert('Failed to add team');
}

async function deleteTeam(name) {
    if(!confirm('Are you sure?')) return;
    const user = getUser();
    const res = await fetch('/api/teams/' + encodeURIComponent(name), {
        method: 'DELETE',
        headers: { 'Authorization': 'Bearer ' + user.token }
    });
    if(res.ok) loadTeams();
    else alert('Failed to delete');
}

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
