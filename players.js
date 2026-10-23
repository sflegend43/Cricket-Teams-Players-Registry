// players.js: Player Registry
// RBAC: Admin adds, edits and deletes | TeamManager edits players on their own team | Fan views only

const { getUser, esc, toast } = window.CricketShell;

let allPlayers  = [];
let currentRole = '';
let pendingDelete = null;

const COUNTRY_CODE = {
    pakistan: 'pk', india: 'in', australia: 'au', england: 'gb-eng',
    'south africa': 'za', 'new zealand': 'nz', 'west indies': 'jm',
    'sri lanka': 'lk', bangladesh: 'bd', afghanistan: 'af'
};
const ROLE_LABEL = {
    Batsman: 'Batsman', Bowler: 'Bowler',
    AllRounder: 'All-Rounder', WicketKeeper: 'Keeper'
};

function authHeaders() {
    const u = getUser();
    return { 'Content-Type': 'application/json', ...(u?.token ? { Authorization: 'Bearer ' + u.token } : {}) };
}

function flagUrl(nat) {
    const code = COUNTRY_CODE[(nat || '').toLowerCase()];
    return code ? 'https://flagcdn.com/24x18/' + code + '.png' : '';
}
function flagImg(nat, cls) {
    const url = flagUrl(nat);
    return url ? '<img ' + (cls ? 'class="' + cls + '" ' : '') + 'src="' + url + '" alt="" width="20" height="15" onerror="this.remove()">' : '';
}

function isAdmin() { return getUser()?.role === 'Admin'; }
function isManager() { const r = getUser()?.role; return r === 'TeamManager' || r === 'Manager'; }
function canEdit(p) {
    if (isAdmin()) return true;
    const u = getUser();
    return isManager() && !!u.managedTeam && u.managedTeam === p.teamName;
}

/* ── Modals ── */
function openModal(id) {
    const m = document.getElementById(id);
    m.classList.add('active');
    m.querySelector('input:not([type=hidden]), select, button.btn-d')?.focus();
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

function showError(id, msg) {
    const el = document.getElementById(id);
    el.textContent = msg;
    el.classList.toggle('show', !!msg);
}

/* ── Init ── */
document.addEventListener('DOMContentLoaded', () => {
    if (isAdmin()) document.getElementById('add-player-btn').hidden = false;

    document.getElementById('searchInput').addEventListener('input', applyFilters);
    document.getElementById('countrySelect').addEventListener('change', applyFilters);
    document.getElementById('role-filters').addEventListener('click', (e) => {
        const btn = e.target.closest('.filter-btn');
        if (!btn) return;
        currentRole = btn.dataset.role;
        document.querySelectorAll('#role-filters .filter-btn').forEach(b => {
            const on = b === btn;
            b.classList.toggle('active', on);
            b.setAttribute('aria-pressed', String(on));
        });
        applyFilters();
    });

    document.getElementById('add-player-btn').addEventListener('click', openAddModal);
    document.getElementById('add-player-form').addEventListener('submit', (e) => { e.preventDefault(); submitAdd(); });
    document.getElementById('edit-player-form').addEventListener('submit', (e) => { e.preventDefault(); submitEdit(); });
    document.getElementById('delete-confirm').addEventListener('click', confirmDelete);

    document.getElementById('players-grid').addEventListener('click', (e) => {
        const btn = e.target.closest('[data-action]');
        if (!btn) {
            if (e.target.closest('#clear-filters')) clearFilters();
            if (e.target.closest('#retry-load')) loadPlayers();
            return;
        }
        const p = allPlayers.find(x => x.playerID === btn.dataset.id);
        if (!p) return;
        if (btn.dataset.action === 'edit') openEditModal(p);
        if (btn.dataset.action === 'delete') openDeleteModal(p);
    });

    loadPlayers();
});

/* ── Load ── */
async function loadPlayers() {
    const grid = document.getElementById('players-grid');
    grid.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><h3>Loading players</h3></div>';
    try {
        const res = await fetch('/api/players', { headers: authHeaders() });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        allPlayers = await res.json();

        const sel = document.getElementById('countrySelect');
        const keep = sel.value;
        const countries = [...new Set(allPlayers.map(p => p.playerNationality).filter(Boolean))].sort();
        sel.innerHTML = '<option value="">All Countries</option>' +
            countries.map(c => '<option value="' + esc(c) + '">' + esc(c) + '</option>').join('');
        sel.value = countries.includes(keep) ? keep : '';

        applyFilters();
    } catch (err) {
        console.error(err);
        document.getElementById('player-count-label').textContent = 'Players could not be loaded.';
        grid.innerHTML = '<div class="state"><h3>Could not load players</h3>' +
            '<p>Check that the server is running (python app.py), then try again.</p>' +
            '<button type="button" class="btn btn-p btn-sm" id="retry-load">Try again</button></div>';
    }
}

/* ── Filter ── */
function clearFilters() {
    document.getElementById('searchInput').value = '';
    document.getElementById('countrySelect').value = '';
    document.querySelector('#role-filters .filter-btn[data-role=""]').click();
}

function applyFilters() {
    const search  = document.getElementById('searchInput').value.trim().toLowerCase();
    const country = document.getElementById('countrySelect').value;

    const grouped = {};
    let total = 0;
    allPlayers.forEach(p => {
        if (currentRole && p.playerRole !== currentRole) return;
        if (search && !(p.playerName || '').toLowerCase().includes(search)) return;
        if (country && p.playerNationality !== country) return;
        const c = p.playerNationality || 'Unknown';
        (grouped[c] = grouped[c] || []).push(p);
        total++;
    });

    document.getElementById('player-count-label').textContent =
        total + ' player' + (total !== 1 ? 's' : '') + ' found';
    renderPlayers(grouped);
}

/* ── Render ── */
function statsRow(p) {
    const m = p.matchesPlayed || 0, r = p.runsScored || 0, w = p.wicketsTaken || 0;
    if (!m && !r && !w) return '';
    return '<div class="pc-stats">' +
        '<div><div class="pc-stat-v">' + m + '</div><div class="pc-stat-l">Matches</div></div>' +
        '<div><div class="pc-stat-v">' + r + '</div><div class="pc-stat-l">Runs</div></div>' +
        '<div><div class="pc-stat-v">' + w + '</div><div class="pc-stat-l">Wickets</div></div>' +
        '</div>';
}

function playerCard(p) {
    const pic = p.playerPic && p.playerPic !== 'undefined' && p.playerPic !== 'null' ? p.playerPic : 'dummy.png';
    const label = ROLE_LABEL[p.playerRole] || p.playerRole || 'Player';

    let actions = '';
    if (canEdit(p)) actions += '<button type="button" class="btn btn-o btn-sm" data-action="edit" data-id="' + esc(p.playerID) + '" aria-label="Edit ' + esc(p.playerName) + '">Edit</button>';
    if (isAdmin()) actions += '<button type="button" class="btn btn-d btn-sm" data-action="delete" data-id="' + esc(p.playerID) + '" aria-label="Delete ' + esc(p.playerName) + '">Delete</button>';

    return '<article class="card player-card">' +
        '<div class="pc-hero">' +
            '<img class="pc-img' + (pic === 'dummy.png' ? ' is-fallback' : '') + '" src="' + esc(pic) + '" alt="' + esc(p.playerName) + '" loading="lazy" width="400" height="500" ' +
                'onerror="this.onerror=null;this.src=\'dummy.png\';this.classList.add(\'is-fallback\')">' +
            '<span class="pc-role">' + esc(label) + '</span>' +
        '</div>' +
        '<div class="pc-body">' +
            '<div class="pc-name">' + esc(p.playerName) + '</div>' +
            '<div class="pc-nat">' + flagImg(p.playerNationality) + esc(p.playerNationality || '') + '</div>' +
            statsRow(p) +
            (actions ? '<div class="pc-actions">' + actions + '</div>' : '') +
        '</div>' +
    '</article>';
}

function renderPlayers(grouped) {
    const grid = document.getElementById('players-grid');
    const keys = Object.keys(grouped).sort();

    if (!keys.length) {
        grid.innerHTML = allPlayers.length
            ? '<div class="state"><h3>No players match your filters</h3><p>Try a different name, country or role.</p>' +
              '<button type="button" class="btn btn-o btn-sm" id="clear-filters">Clear filters</button></div>'
            : '<div class="state"><h3>No players in the registry yet</h3><p>Players will appear here once they are added.</p></div>';
        return;
    }

    grid.innerHTML = keys.map(c => {
        const list = grouped[c];
        return '<section class="group" aria-label="' + esc(c) + '">' +
            '<div class="group-head">' + flagImg(c, 'group-flag') +
                '<h2 class="group-title">' + esc(c) + '</h2>' +
                '<span class="group-count">' + list.length + ' player' + (list.length !== 1 ? 's' : '') + '</span>' +
            '</div>' +
            '<div class="player-grid">' + list.map(playerCard).join('') + '</div>' +
        '</section>';
    }).join('');
}

/* ── Add ── */
async function openAddModal() {
    document.getElementById('add-player-form').reset();
    showError('add-error', '');
    openModal('addModal');
    try {
        const res = await fetch('/api/teams', { headers: authHeaders() });
        if (res.ok) {
            const teams = await res.json();
            document.getElementById('add-team').innerHTML = '<option value="">No team</option>' +
                teams.map(t => '<option value="' + esc(t.teamName) + '">' + esc(t.teamName) + '</option>').join('');
        }
    } catch { /* team list is optional; "No team" still works */ }
}

async function submitAdd() {
    const name = document.getElementById('add-name').value.trim();
    const body = {
        playerName:        name,
        playerNationality: document.getElementById('add-nat').value.trim(),
        teamName:          document.getElementById('add-team').value || null,
        playerRole:        document.getElementById('add-role').value,
        playerDOB:         '1995-01-01',
        playerPic:         'Players Pics/' + name + '.png'
    };
    const btn = document.getElementById('add-submit');
    btn.disabled = true; btn.textContent = 'Adding...';
    showError('add-error', '');
    try {
        const res  = await fetch('/api/players', { method: 'POST', headers: authHeaders(), body: JSON.stringify(body) });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) { showError('add-error', data.error || 'Could not add the player.'); return; }
        toast(name + ' added.');
        closeModal('addModal');
        await loadPlayers();
    } catch {
        showError('add-error', 'Could not reach the server.');
    } finally {
        btn.disabled = false; btn.textContent = 'Add Player';
    }
}

/* ── Edit ── */
function openEditModal(p) {
    document.getElementById('edit-pid').value     = p.playerID;
    document.getElementById('edit-name').value    = p.playerName || '';
    document.getElementById('edit-nat').value     = p.playerNationality || '';
    document.getElementById('edit-role').value    = p.playerRole || 'Batsman';
    document.getElementById('edit-matches').value = p.matchesPlayed || 0;
    document.getElementById('edit-runs').value    = p.runsScored || 0;
    document.getElementById('edit-wickets').value = p.wicketsTaken || 0;
    // Only the team manager endpoint saves these numbers.
    document.getElementById('edit-stats').hidden  = !isManager();
    showError('edit-error', '');
    openModal('editModal');
}

async function submitEdit() {
    const pid  = document.getElementById('edit-pid').value;
    const body = {
        playerName:        document.getElementById('edit-name').value.trim(),
        playerNationality: document.getElementById('edit-nat').value.trim(),
        playerRole:        document.getElementById('edit-role').value
    };
    if (isManager()) {
        body.matchesPlayed = parseInt(document.getElementById('edit-matches').value, 10) || 0;
        body.runsScored    = parseInt(document.getElementById('edit-runs').value, 10) || 0;
        body.wicketsTaken  = parseInt(document.getElementById('edit-wickets').value, 10) || 0;
    }
    const btn = document.getElementById('edit-submit');
    btn.disabled = true; btn.textContent = 'Saving...';
    showError('edit-error', '');
    try {
        const res  = await fetch('/api/players/' + encodeURIComponent(pid), { method: 'PUT', headers: authHeaders(), body: JSON.stringify(body) });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) { showError('edit-error', data.error || 'Update failed.'); return; }
        toast(body.playerName + ' updated.');
        closeModal('editModal');
        await loadPlayers();
    } catch {
        showError('edit-error', 'Could not reach the server.');
    } finally {
        btn.disabled = false; btn.textContent = 'Save Changes';
    }
}

/* ── Delete ── */
function openDeleteModal(p) {
    pendingDelete = p;
    document.getElementById('delete-text').textContent = 'Delete "' + p.playerName + '"? This cannot be undone.';
    openModal('deleteModal');
}

async function confirmDelete() {
    if (!pendingDelete) return;
    const p = pendingDelete;
    const btn = document.getElementById('delete-confirm');
    btn.disabled = true;
    try {
        const res  = await fetch('/api/players/' + encodeURIComponent(p.playerID), { method: 'DELETE', headers: authHeaders() });
        const data = await res.json().catch(() => ({}));
        closeModal('deleteModal');
        if (!res.ok) { toast(data.error || 'Delete failed.', 'error'); return; }
        toast(p.playerName + ' deleted.');
        pendingDelete = null;
        await loadPlayers();
    } catch {
        closeModal('deleteModal');
        toast('Could not reach the server.', 'error');
    } finally {
        btn.disabled = false;
    }
}
