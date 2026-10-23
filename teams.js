// teams.js: Teams Directory
// Admin adds and deletes teams. Everyone can view rosters.

const { getUser, esc, toast } = window.CricketShell;

let allTeams = [];
let allPlayers = [];
let pendingDelete = null;

function authHeaders() {
    const u = getUser();
    return { 'Content-Type': 'application/json', ...(u?.token ? { Authorization: 'Bearer ' + u.token } : {}) };
}
function isAdmin() { return getUser()?.role === 'Admin'; }

/* ── Modals ── */
function openModal(id) {
    const m = document.getElementById(id);
    m.classList.add('active');
    m.querySelector('input, button.btn-d')?.focus();
}
function closeModal(id) { document.getElementById(id).classList.remove('active'); }

document.addEventListener('click', (e) => {
    const closer = e.target.closest('[data-close]');
    if (closer) { closeModal(closer.dataset.close); return; }
    if (e.target.classList.contains('modal-overlay')) e.target.classList.remove('active');
});
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active'));
});

function showError(msg) {
    const el = document.getElementById('team-error');
    el.textContent = msg;
    el.classList.toggle('show', !!msg);
}

/* ── Init ── */
document.addEventListener('DOMContentLoaded', () => {
    if (isAdmin()) document.getElementById('add-team-btn').hidden = false;

    document.getElementById('add-team-btn').addEventListener('click', () => {
        document.getElementById('add-team-form').reset();
        showError('');
        openModal('addTeamModal');
    });
    document.getElementById('add-team-form').addEventListener('submit', (e) => { e.preventDefault(); addTeam(); });
    document.getElementById('delete-team-confirm').addEventListener('click', confirmDelete);
    document.getElementById('roster-close').addEventListener('click', closeRoster);

    document.getElementById('teams-grid').addEventListener('click', (e) => {
        if (e.target.closest('#retry-load')) { loadTeams(); return; }
        const btn = e.target.closest('[data-action]');
        if (!btn) return;
        const team = allTeams.find(t => t.teamName === btn.dataset.team);
        if (!team) return;
        if (btn.dataset.action === 'roster') viewRoster(team.teamName);
        if (btn.dataset.action === 'delete') openDeleteModal(team);
    });

    loadTeams();
});

/* ── Load ── */
async function loadTeams() {
    const grid = document.getElementById('teams-grid');
    grid.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><h3>Loading teams</h3></div>';
    try {
        const [tRes, pRes] = await Promise.all([
            fetch('/api/teams', { headers: authHeaders() }),
            fetch('/api/players', { headers: authHeaders() })
        ]);
        if (!tRes.ok || !pRes.ok) throw new Error('HTTP ' + tRes.status + '/' + pRes.status);
        allTeams = await tRes.json();
        allPlayers = await pRes.json();
        renderTeams();
    } catch (err) {
        console.error(err);
        document.getElementById('team-count-label').textContent = 'Teams could not be loaded.';
        grid.innerHTML = '<div class="state"><h3>Could not load teams</h3>' +
            '<p>Check that the server is running (python app.py), then try again.</p>' +
            '<button type="button" class="btn btn-p btn-sm" id="retry-load">Try again</button></div>';
    }
}

/* ── Render ── */
function rosterFor(teamName) { return allPlayers.filter(p => p.teamName === teamName); }

function renderTeams() {
    const grid = document.getElementById('teams-grid');
    const n = allTeams.length;
    document.getElementById('team-count-label').textContent = n + ' team' + (n !== 1 ? 's' : '') + ' registered';

    if (!n) {
        grid.innerHTML = '<div class="state"><h3>No teams registered yet</h3><p>' +
            (isAdmin() ? 'Use Add Team to register the first one.' : 'Teams will appear here once an admin adds them.') + '</p></div>';
        return;
    }

    const admin = isAdmin();
    grid.innerHTML = '<div class="team-grid">' + allTeams.map(t => {
        const count = rosterFor(t.teamName).length;
        return '<article class="card team-card">' +
            '<h3>' + esc(t.teamName) + '</h3>' +
            '<div class="team-country">' + esc(t.country) + '</div>' +
            '<dl class="team-meta">' +
                '<dt>Head coach</dt><dd>' + (t.headCoach ? esc(t.headCoach) : 'Not listed') + '</dd>' +
                '<dt>Manager</dt><dd>' + (t.managerName ? esc(t.managerName) : 'Not listed') + '</dd>' +
                '<dt>Players</dt><dd>' + count + '</dd>' +
            '</dl>' +
            '<div class="team-actions">' +
                '<button type="button" class="btn btn-p btn-sm" data-action="roster" data-team="' + esc(t.teamName) + '">View Roster</button>' +
                (admin ? '<button type="button" class="btn btn-d btn-sm" data-action="delete" data-team="' + esc(t.teamName) + '" aria-label="Delete ' + esc(t.teamName) + '">Delete</button>' : '') +
            '</div>' +
        '</article>';
    }).join('') + '</div>';
}

/* ── Roster ── */
const ROLE_LABEL = { Batsman: 'Batsman', Bowler: 'Bowler', AllRounder: 'All-Rounder', WicketKeeper: 'Wicket-Keeper' };

function viewRoster(teamName) {
    const roster = rosterFor(teamName);
    const section = document.getElementById('roster-section');
    document.getElementById('roster-team-name').textContent = teamName;

    document.getElementById('roster-list').innerHTML = roster.length
        ? '<div class="roster-list">' + roster.map(p => {
            const pic = p.playerPic && p.playerPic !== 'undefined' && p.playerPic !== 'null' ? p.playerPic : 'dummy.png';
            return '<div class="card roster-item">' +
                '<img src="' + esc(pic) + '" alt="" width="48" height="48" loading="lazy" ' +
                    (pic === 'dummy.png' ? 'class="is-fallback" ' : '') +
                    'onerror="this.onerror=null;this.src=\'dummy.png\';this.classList.add(\'is-fallback\')">' +
                '<div><div class="roster-name">' + esc(p.playerName) + '</div>' +
                '<div class="roster-role">' + esc(ROLE_LABEL[p.playerRole] || p.playerRole || 'Player') + '</div></div>' +
            '</div>';
        }).join('') + '</div>'
        : '<div class="state"><h3>No players on this roster yet</h3><p>Players are not assigned to ' + esc(teamName) + ' in the registry.</p></div>';

    section.hidden = false;
    section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function closeRoster() { document.getElementById('roster-section').hidden = true; }

/* ── Add ── */
async function addTeam() {
    const payload = {
        teamName:    document.getElementById('t-name').value.trim(),
        country:     document.getElementById('t-country').value.trim(),
        headCoach:   document.getElementById('t-coach').value.trim(),
        managerName: document.getElementById('t-manager').value.trim()
    };
    const btn = document.getElementById('team-submit');
    btn.disabled = true; btn.textContent = 'Adding...';
    showError('');
    try {
        const res = await fetch('/api/teams', { method: 'POST', headers: authHeaders(), body: JSON.stringify(payload) });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) { showError(data.error || 'Could not add the team. The name may already exist.'); return; }
        toast(payload.teamName + ' added.');
        closeModal('addTeamModal');
        await loadTeams();
    } catch {
        showError('Could not reach the server.');
    } finally {
        btn.disabled = false; btn.textContent = 'Add Team';
    }
}

/* ── Delete ── */
function openDeleteModal(team) {
    pendingDelete = team;
    document.getElementById('delete-team-text').textContent = 'Delete "' + team.teamName + '"? This cannot be undone.';
    openModal('deleteTeamModal');
}

async function confirmDelete() {
    if (!pendingDelete) return;
    const team = pendingDelete;
    const btn = document.getElementById('delete-team-confirm');
    btn.disabled = true;
    try {
        const res = await fetch('/api/teams/' + encodeURIComponent(team.teamName), { method: 'DELETE', headers: authHeaders() });
        const data = await res.json().catch(() => ({}));
        closeModal('deleteTeamModal');
        if (!res.ok) { toast(data.error || 'Delete failed.', 'error'); return; }
        toast(team.teamName + ' deleted.');
        pendingDelete = null;
        closeRoster();
        await loadTeams();
    } catch {
        closeModal('deleteTeamModal');
        toast('Could not reach the server.', 'error');
    } finally {
        btn.disabled = false;
    }
}
