// players.js — Player Registry (root app)
// RBAC: Admin → add + edit + delete | Manager → edit only | Fan → view only

const API = '';   // same-origin (Flask serves both)

let allPlayers   = [];
let currentRole  = '';
let teamNames    = [];

/* ── Helpers ── */
function getUser() {
    try { return JSON.parse(localStorage.getItem('cricketUser')); }
    catch { return null; }
}
function logout() {
    localStorage.removeItem('cricketUser');
    window.location.href = 'login.html';
}
function authHeaders(extra = {}) {
    const u = getUser();
    return { 'Content-Type': 'application/json', ...(u?.token ? { Authorization: `Bearer ${u.token}` } : {}), ...extra };
}
function showToast(msg, type = 'success') {
    const c = document.getElementById('flash-container');
    if (!c) return;
    const d = document.createElement('div');
    d.className = `flash flash-${type}`;
    d.textContent = msg;
    c.appendChild(d);
    setTimeout(() => d.remove(), 3500);
}

const COUNTRY_CODE = {
    pakistan: 'pk', india: 'in', australia: 'au', england: 'gb-eng',
    'south africa': 'za', 'new zealand': 'nz', 'west indies': 'jm',
    'sri lanka': 'lk', bangladesh: 'bd', afghanistan: 'af'
};
function flagImg(nat) {
    const code = COUNTRY_CODE[nat?.toLowerCase()] || 'xx';
    return `<img src="https://flagcdn.com/24x18/${code}.png" alt="" onerror="this.style.display='none'">`;
}

const ROLE_CLASS = {
    Batsman: 'batsman', Bowler: 'bowler',
    AllRounder: 'allrounder', WicketKeeper: 'wicketkeeper'
};
const ROLE_LABEL = {
    Batsman: 'Batsman', Bowler: 'Bowler',
    AllRounder: 'All-Rounder', WicketKeeper: 'Keeper'
};

/* ── Init ── */
document.addEventListener('DOMContentLoaded', async () => {
    const user = getUser();
    if (!user) { window.location.href = 'login.html'; return; }

    // Set nav info
    const nameEl   = document.getElementById('user-name-display');
    const roleEl   = document.getElementById('user-role-display');
    const avatarEl = document.getElementById('user-avatar');
    if (nameEl)   nameEl.textContent   = user.fullname || user.email || 'User';
    if (roleEl)   roleEl.textContent   = user.role || 'Fan';
    if (avatarEl) avatarEl.textContent = (user.fullname || 'U')[0].toUpperCase();

    // Hide add button for non-admins
    if (user.role !== 'Admin') {
        document.getElementById('add-player-btn')?.remove();
    }

    await loadPlayers();
});

/* ── Load ── */
async function loadPlayers() {
    try {
        const user = getUser();
        const res  = await fetch(`${API}/api/players`, { headers: authHeaders() });
        allPlayers = await res.json();

        // Collect unique teams (preserve order)
        teamNames = [...new Set(allPlayers.map(p => p.teamName).filter(Boolean))].sort();

        // Populate team dropdown
        const sel = document.getElementById('teamSelect');
        if (sel && sel.options.length === 1) {
            teamNames.forEach(t => {
                const opt = document.createElement('option');
                opt.value = t; opt.textContent = t;
                sel.appendChild(opt);
            });
        }

        applyFilters();
    } catch (e) {
        console.error(e);
        document.getElementById('players-grid').innerHTML =
            `<p style="color:var(--text-muted);text-align:center;padding:3rem;">Could not connect to server. Make sure app.py is running.</p>`;
    }
}

/* ── Filter ── */
function applyFilters() {
    const search      = (document.getElementById('searchInput')?.value || '').toLowerCase();
    const teamFilter  = document.getElementById('teamSelect')?.value || '';

    const grouped = {};
    let total = 0;

    allPlayers.forEach(p => {
        if (currentRole && p.playerRole !== currentRole) return;
        if (search && !p.playerName.toLowerCase().includes(search)) return;
        if (teamFilter && p.teamName !== teamFilter) return;
        const t = p.teamName || 'No Team';
        if (!grouped[t]) grouped[t] = [];
        grouped[t].push(p);
        total++;
    });

    const label = document.getElementById('player-count-label');
    if (label) label.textContent = `${total} player${total !== 1 ? 's' : ''} found`;

    renderPlayers(grouped);
}

function setRoleFilter(btn, role) {
    currentRole = role;
    document.querySelectorAll('#role-filters .filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    applyFilters();
}

/* ── Render ── */
function renderPlayers(grouped) {
    const grid = document.getElementById('players-grid');
    const user = getUser();

    if (!Object.keys(grouped).length) {
        grid.innerHTML = `<div style="text-align:center;padding:4rem;color:var(--text-muted);">No players match your search.</div>`;
        return;
    }

    const canEdit   = user?.role === 'Admin' || user?.role === 'Manager' || user?.role === 'TeamManager';
    const canDelete = user?.role === 'Admin';

    let html = '';

    Object.keys(grouped).sort().forEach(team => {
        const players = grouped[team];
        html += `
        <div class="team-section">
            <div class="team-section-header">
                <h2 class="team-section-title">${team}</h2>
                <span class="team-section-count">${players.length} players</span>
            </div>
            <div class="players-grid">
        `;

        players.forEach(p => {
            const rc        = ROLE_CLASS[p.playerRole] || 'batsman';
            const roleLabel = ROLE_LABEL[p.playerRole]  || p.playerRole;
            const picSrc    = p.playerPic && p.playerPic !== 'undefined' && p.playerPic !== 'null'
                              ? p.playerPic : 'dummy.png';
            const safeName  = (p.playerName || '').replace(/'/g, "\\'");
            const safeNat   = (p.playerNationality || '').replace(/'/g, "\\'");

            let actionBtns = '';
            if (canEdit) {
                actionBtns += `<button class="pc-action-btn edit-btn" title="Edit player"
                    onclick="openEditModal('${p.playerID}','${safeName}','${safeNat}','${p.playerRole}',${p.matchesPlayed||0},${p.runsScored||0},${p.wicketsTaken||0})">
                    <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                    Edit
                </button>`;
            }
            if (canDelete) {
                actionBtns += `<button class="pc-action-btn del-btn" title="Delete player"
                    onclick="deletePlayer('${p.playerID}','${safeName}')">
                    <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>
                    Delete
                </button>`;
            }

            html += `
            <div class="player-card role-${rc}">
                <div class="pc-hero">
                    <img class="pc-hero-img" src="${picSrc}" alt="${p.playerName}"
                         onerror="this.src='dummy.png'">
                    <span class="pc-role-badge">${roleLabel}</span>
                    <div class="pc-flag">
                        ${flagImg(p.playerNationality)}
                        ${p.playerNationality || ''}
                    </div>
                </div>
                <div class="pc-body">
                    <div class="pc-name">${p.playerName}</div>
                    <div class="pc-telemetry">
                        <div class="pc-stats-grid">
                            <div class="pc-stat">
                                <div class="pc-stat-label">Matches</div>
                                <div class="pc-stat-value matches">${p.matchesPlayed || 0}</div>
                            </div>
                            <div class="pc-stat">
                                <div class="pc-stat-label">Runs</div>
                                <div class="pc-stat-value runs">${p.runsScored || 0}</div>
                            </div>
                            <div class="pc-stat">
                                <div class="pc-stat-label">Wickets</div>
                                <div class="pc-stat-value wickets">${p.wicketsTaken || 0}</div>
                            </div>
                        </div>
                    </div>
                    ${actionBtns ? `<div class="pc-actions-row">${actionBtns}</div>` : ''}
                </div>
            </div>`;
        });

        html += `</div></div>`;
    });

    grid.innerHTML = html;
}

/* ── Add Modal ── */
function openAddModal() {
    document.getElementById('add-player-form').reset();
    document.getElementById('addModal').style.display = 'flex';
}
function closeAddModal() {
    document.getElementById('addModal').style.display = 'none';
}
async function submitAdd() {
    const user = getUser();
    const body = {
        playerName:        document.getElementById('add-name').value.trim(),
        playerNationality: document.getElementById('add-nat').value.trim(),
        teamName:          document.getElementById('add-team').value.trim(),
        playerRole:        document.getElementById('add-role').value,
        playerDOB:         '1995-01-01',
        playerPic:         `Players Pics/${document.getElementById('add-name').value.trim()}.png`
    };
    try {
        const res  = await fetch(`${API}/api/players`, {
            method: 'POST', headers: authHeaders(), body: JSON.stringify(body)
        });
        const data = await res.json();
        if (!res.ok) { showToast(data.error || 'Failed to add', 'error'); return; }
        showToast(`${body.playerName} added!`);
        closeAddModal();
        await loadPlayers();
    } catch { showToast('Server error.', 'error'); }
}

/* ── Edit Modal ── */
function openEditModal(pid, name, nat, role, matches, runs, wickets) {
    document.getElementById('edit-pid').value     = pid;
    document.getElementById('edit-name').value    = name;
    document.getElementById('edit-nat').value     = nat;
    document.getElementById('edit-role').value    = role;
    document.getElementById('edit-matches').value = matches;
    document.getElementById('edit-runs').value    = runs;
    document.getElementById('edit-wickets').value = wickets;
    document.getElementById('editModal').style.display = 'flex';
}
function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
}
async function submitEdit() {
    const pid  = document.getElementById('edit-pid').value;
    const body = {
        playerName:        document.getElementById('edit-name').value.trim(),
        playerNationality: document.getElementById('edit-nat').value.trim(),
        playerRole:        document.getElementById('edit-role').value,
        matchesPlayed:     parseInt(document.getElementById('edit-matches').value) || 0,
        runsScored:        parseInt(document.getElementById('edit-runs').value)    || 0,
        wicketsTaken:      parseInt(document.getElementById('edit-wickets').value) || 0,
    };
    try {
        const res  = await fetch(`${API}/api/players/${encodeURIComponent(pid)}`, {
            method: 'PUT', headers: authHeaders(), body: JSON.stringify(body)
        });
        const data = await res.json();
        if (!res.ok) { showToast(data.error || 'Update failed', 'error'); return; }
        showToast(`${body.playerName} updated!`);
        closeEditModal();
        await loadPlayers();
    } catch { showToast('Server error.', 'error'); }
}

/* ── Delete ── */
async function deletePlayer(pid, name) {
    if (!confirm(`Delete "${name}"? This cannot be undone.`)) return;
    try {
        const res  = await fetch(`${API}/api/players/${encodeURIComponent(pid)}`, {
            method: 'DELETE', headers: authHeaders()
        });
        const data = await res.json();
        if (!res.ok) { showToast(data.error || 'Delete failed', 'error'); return; }
        showToast(`${name} deleted.`);
        await loadPlayers();
    } catch { showToast('Server error.', 'error'); }
}

/* ── Close modals on overlay click ── */
['addModal', 'editModal'].forEach(id => {
    document.getElementById(id)?.addEventListener('click', function(e) {
        if (e.target === this) this.style.display = 'none';
    });
});
