

const BATTING_POSITION_LABELS = {

    'TOP_ORDER': 'Top Order',

    'MIDDLE_ORDER': 'Middle Order',

    'LOWER_ORDER': 'Lower Order',

    'TAIL': 'Tail',

    'Top Order': 'Top Order',

    'Middle Order': 'Middle Order',

    'Lower Order': 'Lower Order',

    'Tail': 'Tail'

};



function formatBattingPosition(val) {

    if (!val) return 'Middle Order';

    const v = String(val).toUpperCase();

    if (v.includes('TOP')) return 'Top Order';

    if (v.includes('LOWER')) return 'Lower Order';

    if (v.includes('TAIL')) return 'Tail';

    return 'Middle Order';

}



function toBattingPositionCode(val) {

    if (!val) return 'MIDDLE_ORDER';

    const v = String(val).toUpperCase();

    if (v.includes('TOP')) return 'TOP_ORDER';

    if (v.includes('LOWER')) return 'LOWER_ORDER';

    if (v.includes('TAIL')) return 'TAIL';

    return 'MIDDLE_ORDER';

}



const ROLE_ICONS = {

    'Batsman': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 19 9.5-9.5"/><rect x="12.4" y="3.6" width="6" height="11" rx="2" transform="rotate(45 15.4 9.1)"/><path d="m4 20 1.6-1.6"/></svg>',

    'Bowler': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M6 6.5c3.5 2.5 3.5 8.5 0 11M18 6.5c-3.5 2.5-3.5 8.5 0 11"/></svg>',

    'AllRounder': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 2 5 13.5h6L10 22l9-12h-6.2L13.5 2Z"/></svg>',

    'WicketKeeper': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 4v16a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V4"/><path d="M9 4v6M15 4v6"/></svg>'

};



// players.js: Player Registry

// RBAC: Admin adds, edits and deletes | TeamManager edits players on their own team | Fan views only



const { getUser, esc, toast } = window.CricketShell;



let allPlayers  = [];

let currentRole = '';

let pendingDelete = null;





const TEAM_CREST_MAP = {

    'afghanistan': 'images/teams/afghanistan-cricket-logo.png',

    'afghanistan cricket team': 'images/teams/afghanistan-cricket-logo.png',

    'australia': 'images/teams/australia-cricket-logo.png',

    'australian cricket team': 'images/teams/australia-cricket-logo.png',

    'bangladesh': 'images/teams/bangladesh-cricket-logo.png',

    'bangladesh cricket team': 'images/teams/bangladesh-cricket-logo.png',

    'england': 'images/teams/england-cricket-logo.png',

    'england cricket team': 'images/teams/england-cricket-logo.png',

    'india': 'images/teams/india-cricket-logo.png',

    'indian cricket team': 'images/teams/india-cricket-logo.png',

    'new zealand': 'images/teams/new-zealand-cricket-logo.png',

    'new zealand cricket team': 'images/teams/new-zealand-cricket-logo.png',

    'pakistan': 'images/teams/pakistan-cricket-logo.png',

    'pakistan cricket team': 'images/teams/pakistan-cricket-logo.png',

    'south africa': 'images/teams/south-africa-cricket-logo.png',

    'south africa cricket team': 'images/teams/south-africa-cricket-logo.png',

    'sri lanka': 'images/teams/sri-lanka-cricket-logo.png',

    'sri lanka cricket team': 'images/teams/sri-lanka-cricket-logo.png',

    'west indies': 'images/teams/west-indies-cricket-logo.png',

    'west indies cricket team': 'images/teams/west-indies-cricket-logo.png'

};



function teamCrestUrl(name) {

    if (!name) return '';

    const key = name.toLowerCase().trim();

    return TEAM_CREST_MAP[key] || '';

}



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

    const token = (u && u.token) || localStorage.getItem('cricketToken') || '';

    return { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) };

}



function flagUrl(nat) {

    const code = COUNTRY_CODE[(nat || '').toLowerCase()];

    return code ? 'https://flagcdn.com/24x18/' + code + '.png' : '';

}

function flagImg(nat, cls) {

    const url = flagUrl(nat);

    return url ? '<img ' + (cls ? 'class="' + cls + '" ' : '') + 'src="' + url + '" alt="" width="20" height="15" onerror="this.remove()">' : '';

}



function isAdmin() { const r = (getUser()?.role || '').toLowerCase(); return r === 'admin'; }

window.CricketRefresh = () => { loadPlayers(); };

function isManager() { const r = (getUser()?.role || '').toLowerCase(); return r === 'manager' || r === 'teammanager'; }

function canEdit(p) {

    if (p && p.canEdit !== undefined) return p.canEdit;

    if (isAdmin()) return true;

    const u = getUser();

    const team = u ? (u.teamName || u.managedTeam || '') : '';

    return isManager() && !!team && team.toLowerCase() === (p.teamName || '').toLowerCase();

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

    const hero = e.target.closest ? e.target.closest('.pc-hero') : null;

    if (hero && (e.key === 'Enter' || e.key === ' ')) {

        e.preventDefault();

        hero.click();

    }

});



function showError(id, msg) {

    const el = document.getElementById(id);

    el.textContent = msg;

    el.classList.toggle('show', !!msg);

}



/* ── Init ── */

document.addEventListener('DOMContentLoaded', () => {

    if (isAdmin()) document.getElementById('add-player-btn').hidden = false;



    const searchInput = document.getElementById('searchInput');

    if (searchInput) searchInput.addEventListener('input', applyFilters);



    const countrySel = document.getElementById('countrySelect');

    if (countrySel) countrySel.addEventListener('change', applyFilters);



    const roleFilters = document.getElementById('role-filters');

    if (roleFilters) {

        roleFilters.addEventListener('click', (e) => {

            const btn = e.target.closest('.filter-btn, .filter-chip');

            if (!btn) return;

            currentRole = btn.dataset.role;

            roleFilters.querySelectorAll('.filter-btn, .filter-chip').forEach(b => {

                const on = b === btn;

                b.classList.toggle('active', on);

                b.setAttribute('aria-pressed', String(on));

            });

            applyFilters();

        });

    }



    document.getElementById('add-player-btn').addEventListener('click', openAddModal);

    document.getElementById('add-player-form').addEventListener('submit', (e) => { e.preventDefault(); submitAdd(); });

    setupAddPic();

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

        if (btn.dataset.action === 'info') openPlayerModal(p);

        if (btn.dataset.action === 'edit') openEditModal(p);

        if (btn.dataset.action === 'delete') openDeleteModal(p);

    });



    document.getElementById('playerCardModal')?.addEventListener('click', (e) => {

        const btn = e.target.closest('[data-action]');

        if (!btn) return;

        const p = allPlayers.find(x => x.playerID === btn.dataset.id);

        if (!p) return;

        closeModal('playerCardModal');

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

        if (res.status === 401) {
            window.CricketShell.handleUnauthorized();
            return;
        }
        if (!res.ok) throw new Error('HTTP ' + res.status);

        allPlayers = await res.json();



        const sel = document.getElementById('countrySelect');

        const keep = sel ? sel.value : '';

        const countries = [...new Set(allPlayers.map(p => p.playerNationality).filter(Boolean))].sort();

        const opts = '<option value="">All Countries</option>' +

            countries.map(c => '<option value="' + esc(c) + '">' + esc(c) + '</option>').join('');

        if (sel) {

            sel.innerHTML = opts;

            sel.value = countries.includes(keep) ? keep : '';

        }



        applyFilters();

    } catch (err) {

        console.error(err);

        const countLbl = document.getElementById('player-count-label');

        if (countLbl) countLbl.textContent = 'Players could not be loaded.';

        const detail = err && err.message && err.message.startsWith('HTTP ')

            ? 'The server responded with ' + esc(err.message) + '. Please try again.'

            : 'Could not reach the server. Please check your connection and try again.';

        grid.innerHTML = '<div class="state"><h3>Could not load players</h3>' +

            '<p>' + detail + '</p>' +

            '<button type="button" class="btn btn-p btn-sm" id="retry-load">Try again</button></div>';

    }

}



/* ── Filter ── */

function clearFilters() {

    const s = document.getElementById('searchInput');

    if (s) s.value = '';

    const c = document.getElementById('countrySelect');

    if (c) c.value = '';

    const allBtn = document.querySelector('#role-filters [data-role=""]');

    if (allBtn) allBtn.click();

    else applyFilters();

}



function applyFilters() {

    const search  = (document.getElementById('searchInput')?.value || '').trim().toLowerCase();

    const country = document.getElementById('countrySelect')?.value || '';



    const grouped = {};

    let total = 0;

    allPlayers.forEach(p => {

        if (currentRole && p.playerRole !== currentRole) return;

        const matchStr = (

            (p.playerName || '') + ' ' +

            (ROLE_LABEL[p.playerRole] || p.playerRole || '') + ' ' +

            (p.playerNationality || '')

        ).toLowerCase();

        if (search && !matchStr.includes(search)) return;

        if (country && p.playerNationality !== country) return;

        const c = p.playerNationality || 'Unknown';

        (grouped[c] = grouped[c] || []).push(p);

        total++;

    });



    const lblEl = document.getElementById('player-count-label');

    if (lblEl) lblEl.textContent = total + ' player' + (total !== 1 ? 's' : '') + ' found';



    // Sort players alphabetically by name within each country group

    Object.keys(grouped).forEach(c => {

        grouped[c].sort((a, b) => (a.playerName || '').toLowerCase().localeCompare((b.playerName || '').toLowerCase()));

    });



    renderPlayers(grouped);

}



/* ── Render ── */

function statsRow(p) {
    return '';
}



function openPlayerModal(p) {

    const content = document.getElementById('player-modal-content');

    if (content) content.innerHTML = detailedPlayerCard(p);

    openModal('playerCardModal');

}



function playerCard(p) {

    const pic = p.playerPic && p.playerPic !== 'undefined' && p.playerPic !== 'null' ? p.playerPic : 'dummy.png';

    const role = p.playerRole || 'Batsman';

    const label = ROLE_LABEL[role] || role || 'Player';



    let actions = '<button type="button" class="btn btn-o btn-sm btn-info" data-action="info" data-id="' + esc(p.playerID) + '" aria-label="View info for ' + esc(p.playerName) + '" title="View player details">' +

        '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="margin-right:4px;vertical-align:-2px"><circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/></svg>Info' +

    '</button>';



    if (canEdit(p)) {

        actions += '<button type="button" class="btn btn-o btn-sm" data-action="edit" data-id="' + esc(p.playerID) + '" aria-label="Edit ' + esc(p.playerName) + '" title="Edit player">Edit</button>';

    }

    if (isAdmin()) {

        actions += '<button type="button" class="btn btn-d btn-sm" data-action="delete" data-id="' + esc(p.playerID) + '" aria-label="Delete ' + esc(p.playerName) + '" title="Delete player">Delete</button>';

    }



    return '<article class="card player-card" data-player-id="' + esc(p.playerID) + '">' +

        '<div class="pc-hero" data-action="info" data-id="' + esc(p.playerID) + '" role="button" tabindex="0" title="Click to view ' + esc(p.playerName) + ' details">' +

            '<img class="pc-img' + (pic === 'dummy.png' ? ' is-fallback' : '') + '" src="' + esc(pic) + '" alt="' + esc(p.playerName) + '" loading="lazy" width="400" height="500" ' +

                'onerror="this.onerror=null;this.src=\'dummy.png\';this.classList.add(\'is-fallback\')">' +

            '<span class="pc-role">' + esc(label) + '</span>' +

        '</div>' +

        '<div class="pc-body">' +

            '<div class="pc-name" title="' + esc(p.playerName) + '">' + esc(p.playerName) + '</div>' +

            '<div class="pc-nat">' + flagImg(p.playerNationality) + '<span>' + esc(p.playerNationality || '') + '</span></div>' +

            statsRow(p) +

            '<div class="pc-actions">' + actions + '</div>' +

        '</div>' +

    '</article>';

}



function detailedPlayerCard(p) {

    const pic = p.playerPic && p.playerPic !== 'undefined' && p.playerPic !== 'null' ? p.playerPic : 'dummy.png';

    const role = p.playerRole || 'Batsman';

    const label = ROLE_LABEL[role] || role || 'Player';

    const roleIcon = ROLE_ICONS[role] || ROLE_ICONS.Batsman;

    const posLabel = formatBattingPosition(p.battingPosition || p.battingOrder);

    const dob = p.playerDOB || '—';

    const bat = p.battingStyle || '—';

    const bowl = p.bowlingStyle || '—';



    let actions = '';

    if (canEdit(p)) {

        actions += '<button type="button" class="btn edit" data-action="edit" data-id="' + esc(p.playerID) + '" aria-label="Edit ' + esc(p.playerName) + '" title="Edit player">' +

            '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4 16.9V20h3.1L18.4 8.7l-3.1-3.1L4 16.9ZM20.7 6.4a1 1 0 0 0 0-1.4l-2-2a1 1 0 0 0-1.4 0l-1.6 1.6 3.1 3.1 1.9-1.3Z"/></svg>' +

        '</button>';

    }

    if (isAdmin()) {

        actions += '<button type="button" class="btn del" data-action="delete" data-id="' + esc(p.playerID) + '" aria-label="Delete ' + esc(p.playerName) + '" title="Delete player">' +

            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l.8 12.5h9.4L17.5 7M10 11v5.5M14 11v5.5"/></svg>' +

        '</button>';

    }



    let statsMeta = '';



    return '<article class="card detail-player-card" data-player-id="' + esc(p.playerID) + '">' +

        '<div class="top">' +

            '<div class="photo">' +

                '<img class="pc-img' + (pic === 'dummy.png' ? ' is-fallback' : '') + '" src="' + esc(pic) + '" alt="' + esc(p.playerName) + '" loading="lazy" width="400" height="500" ' +

                    'onerror="this.onerror=null;this.src=\'dummy.png\';this.classList.add(\'is-fallback\')">' +

                '<span class="role">' + roleIcon + esc(label) + '</span>' +

            '</div>' +

            '<div class="facts">' +

                '<h3 class="facts-name">' + esc(p.playerName) + '</h3>' +

                '<div class="country">' +

                    '<span class="flag">' + flagImg(p.playerNationality) + '</span>' +

                    '<span>' + esc(p.playerNationality || '') + '</span>' +

                '</div>' +

                '<div class="rule" aria-hidden="true"></div>' +

                '<div class="row">' +

                    '<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/><path d="M8 13.5h.01M12 13.5h.01M16 13.5h.01M8 16.5h.01M12 16.5h.01M16 16.5h.01" stroke-width="2.4"/></svg></span>' +

                    '<div><small>DOB</small><b>' + esc(dob) + '</b></div>' +

                '</div>' +

                '<div class="row">' +

                    '<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m5 19 9.5-9.5"/><rect x="12.4" y="3.6" width="6" height="11" rx="2" transform="rotate(45 15.4 9.1)"/><path d="m4 20 1.6-1.6"/></svg></span>' +

                    '<div><small>Batting</small><b>' + esc(bat) + '</b></div>' +

                '</div>' +

                '<div class="row">' +

                    '<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M6 6.5c3.5 2.5 3.5 8.5 0 11M18 6.5c-3.5 2.5-3.5 8.5 0 11"/></svg></span>' +

                    '<div><small>Bowling</small><b>' + esc(bowl) + '</b></div>' +

                '</div>' +

                '<div class="row">' +

                    '<span class="ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="7.5" r="3.6"/><path d="M5 20c0-3.8 3-6 7-6s7 2.2 7 6v.5H5V20Z"/></svg></span>' +

                    '<div><small>Batting Position</small><b>' + esc(posLabel) + '</b></div>' +

                '</div>' +

            '</div>' +

        '</div>' +

        '<div class="strip">' +

            '<span class="bar" aria-hidden="true"></span>' +

            (teamCrestUrl(p.teamName || p.playerNationality) ? '<div class="who-crest"><img src="' + esc(teamCrestUrl(p.teamName || p.playerNationality)) + '" alt="' + esc(p.teamName || 'Team') + ' crest" width="38" height="38" loading="lazy" onerror="this.onerror=null;this.parentElement.style.display=\'none\'"></div>' : '') +

            '<div class="who">' +

                '<div class="who-team">' + esc(p.teamName || (p.playerNationality ? p.playerNationality + ' Cricket Team' : 'National Team')) + '</div>' +

                '<div class="who-type"><span class="kind-dot"></span>National Team</div>' +

            '</div>' +

            (actions ? '<div class="acts">' + actions + '</div>' : '') +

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

function resetAddPic() {

    const input = document.getElementById('add-pic');

    if (input) input.value = '';

    const preview = document.getElementById('add-pic-preview');

    if (preview) { preview.hidden = true; preview.innerHTML = ''; }

    const status = document.getElementById('add-pic-status');

    if (status) status.textContent = 'No image picked';

}



function setupAddPic() {

    const input = document.getElementById('add-pic');

    if (!input) return;

    input.addEventListener('change', () => {

        const file = input.files?.[0];

        const preview = document.getElementById('add-pic-preview');

        const status = document.getElementById('add-pic-status');



        if (!file) { resetAddPic(); return; }

        if (status) status.textContent = 'Selected: ' + file.name;



        const reader = new FileReader();

        reader.onload = (e) => {

            if (!preview) return;

            preview.hidden = false;

            preview.innerHTML = '<img src="' + e.target.result + '" alt="Selected player photo" width="56" height="56">';

        };

        reader.readAsDataURL(file);

    });

}



async function uploadAddPic(playerID) {

    const file = document.getElementById('add-pic')?.files?.[0];

    if (!file || !playerID) return;



    const status = document.getElementById('add-pic-status');

    if (status) status.textContent = 'Uploading ' + file.name + '...';



    const user = getUser();

    const formData = new FormData();

    formData.append('file', file);

    try {

        const res = await fetch('/api/players/' + encodeURIComponent(playerID) + '/portrait', {

            method: 'POST',

            headers: (user?.token || localStorage.getItem('cricketToken')) ? { Authorization: 'Bearer ' + (user?.token || localStorage.getItem('cricketToken')) } : {},

            body: formData

        });

        const data = await res.json().catch(() => ({}));

        if (!res.ok) { toast(data.error || 'Picture upload failed.', 'error'); return; }

        if (status) status.textContent = 'Uploaded: ' + file.name;

    } catch {

        toast('Picture upload failed.', 'error');

    }

}

async function openAddModal() {

    document.getElementById('add-player-form').reset();

    resetAddPic();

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

    const rawPos = (document.getElementById('add-batting-position')?.value) || 'MIDDLE_ORDER';

    const body = {

        playerName:        name,

        playerNationality: document.getElementById('add-nat').value.trim(),

        teamName:          document.getElementById('add-team').value || null,

        playerRole:        document.getElementById('add-role').value,

        playerDOB:         document.getElementById('add-dob')?.value || '1995-01-01',

        battingStyle:      document.getElementById('add-bat')?.value || 'Right-Hand',

        bowlingStyle:      document.getElementById('add-bowl')?.value.trim() || 'Right-arm Fast',

        battingPosition:   rawPos,

        battingOrder:      formatBattingPosition(rawPos),

        playerPic:         'Players Pics/' + name + '.png'

    };

    const btn = document.getElementById('add-submit');

    btn.disabled = true; btn.textContent = 'Adding...';

    showError('add-error', '');

    try {

        const res  = await fetch('/api/players', { method: 'POST', headers: authHeaders(), body: JSON.stringify(body) });

        const data = await res.json().catch(() => ({}));

        if (!res.ok) { showError('add-error', data.error || 'Could not add the player.'); return; }



        await uploadAddPic(data.playerID);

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

    if (document.getElementById('edit-dob')) document.getElementById('edit-dob').value = p.playerDOB || '1995-01-01';

    if (document.getElementById('edit-bat')) document.getElementById('edit-bat').value = p.battingStyle || 'Right-Hand';

    if (document.getElementById('edit-bowl')) document.getElementById('edit-bowl').value = p.bowlingStyle || '';

    if (document.getElementById('edit-batting-position')) document.getElementById('edit-batting-position').value = toBattingPositionCode(p.battingPosition || p.battingOrder);



    showError('edit-error', '');

    openModal('editModal');

}



async function submitEdit() {

    const pid  = document.getElementById('edit-pid').value;

    const rawPos = (document.getElementById('edit-batting-position')?.value) || 'MIDDLE_ORDER';

    const body = {

        playerName:        document.getElementById('edit-name').value.trim(),

        playerNationality: document.getElementById('edit-nat').value.trim(),

        playerRole:        document.getElementById('edit-role').value,

        playerDOB:         document.getElementById('edit-dob')?.value,

        battingStyle:      document.getElementById('edit-bat')?.value,

        bowlingStyle:      document.getElementById('edit-bowl')?.value.trim(),

        battingPosition:   rawPos,

        battingOrder:      formatBattingPosition(rawPos)

    };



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

