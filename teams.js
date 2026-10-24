// teams.js: Teams Directory
// Displays authentic cricket team crests and distinct country flags.
// Supports search, sort, local image picking for logos, and dedicated roster navigation.

const { getUser, esc, toast } = window.CricketShell;

let allTeams = [];
let allPlayers = [];
let pendingDelete = null;
let searchQuery = '';
let currentSort = 'team-asc';

const COUNTRY_CODE = {
    'pakistan': 'pk',
    'india': 'in',
    'australia': 'au',
    'england': 'gb-eng',
    'south africa': 'za',
    'new zealand': 'nz',
    'west indies': 'jm',
    'sri lanka': 'lk',
    'bangladesh': 'bd',
    'afghanistan': 'af'
};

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

function authHeaders() {
    const u = getUser();
    const token = (u && u.token) || localStorage.getItem('cricketToken') || '';
    return { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) };
}
function isAdmin() { const r = (getUser()?.role || '').toLowerCase(); return r === 'admin'; }

function teamCrestUrl(name) {
    if (!name) return '';
    const key = name.toLowerCase().trim();
    return TEAM_CREST_MAP[key] || '';
}

function flagUrl(team) {
    if (typeof team === 'object' && team !== null) {
        if (team.countryLogo && team.countryLogo.trim()) return team.countryLogo.trim();
        const code = COUNTRY_CODE[(team.country || '').toLowerCase().trim()];
        return code ? 'https://flagcdn.com/w80/' + code + '.png' : '';
    }
    const code = COUNTRY_CODE[(team || '').toLowerCase().trim()];
    return code ? 'https://flagcdn.com/w80/' + code + '.png' : '';
}

function flagImg(team) {
    const url = flagUrl(team);
    const countryName = typeof team === 'object' && team !== null ? (team.country || '') : (team || '');
    if (!url) return '';
    return '<span class="team-flag"><img src="' + esc(url) + '" alt="' + esc(countryName) + ' flag" width="28" height="19" loading="lazy" onerror="this.onerror=null;this.parentElement.style.display=\'none\';"></span>';
}

function crestImg(team) {
    const custom = (team.teamLogo || '').trim();
    if (custom) {
        return '<span class="team-crest-box">' +
            '<img class="team-crest-img" src="' + esc(custom) + '" alt="' + esc(team.teamName) + ' logo" width="36" height="36" loading="lazy" ' +
            'onerror="this.onerror=null;this.parentElement.className=\'team-crest-box empty-crest\';this.remove();">' +
        '</span>';
    }
    const defaultUrl = teamCrestUrl(team.teamName);
    if (defaultUrl) {
        return '<span class="team-crest-box">' +
            '<img class="team-crest-img" src="' + esc(defaultUrl) + '" alt="' + esc(team.teamName) + ' official crest" width="36" height="36" loading="lazy" ' +
            'onerror="this.onerror=null;this.parentElement.className=\'team-crest-box empty-crest\';this.remove();">' +
        '</span>';
    }
    return '<span class="team-crest-box empty-crest" aria-hidden="true"></span>';
}

/* ── Modals ── */
function openModal(id) {
    const m = document.getElementById(id);
    if (!m) return;
    m.classList.add('active');
    m.querySelector('input:not([type="hidden"]), select, button.btn-d')?.focus();
}
function closeModal(id) {
    const m = document.getElementById(id);
    if (m) m.classList.remove('active');
}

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
    if (el) {
        el.textContent = msg;
        el.classList.toggle('show', !!msg);
    }
}

function showEditError(msg) {
    const el = document.getElementById('edit-team-error');
    if (el) {
        el.textContent = msg;
        el.classList.toggle('show', !!msg);
    }
}

/* ── Local File Picker Setup ── */
function setupLocalFilePicker(fileInputId, textInputId, statusId, previewId) {
    const fileEl = document.getElementById(fileInputId);
    const textEl = document.getElementById(textInputId);
    const statusEl = document.getElementById(statusId);
    const previewEl = document.getElementById(previewId);
    if (!fileEl || !textEl) return;

    function updatePreview(url) {
        if (!previewEl) return;
        if (url && url.trim()) {
            previewEl.hidden = false;
            previewEl.innerHTML = '<img src="' + esc(url.trim()) + '" alt="Preview" width="32" height="32" onerror="this.parentElement.hidden=true;">';
        } else {
            previewEl.hidden = true;
            previewEl.innerHTML = '';
        }
    }

    textEl.addEventListener('input', () => {
        updatePreview(textEl.value);
    });

    fileEl.addEventListener('change', async () => {
        const file = fileEl.files?.[0];
        if (!file) return;

        if (statusEl) statusEl.textContent = 'Selected: ' + file.name;

        // Show instant client preview
        const reader = new FileReader();
        reader.onload = (e) => {
            updatePreview(e.target.result);
        };
        reader.readAsDataURL(file);

        // Upload to server if possible
        try {
            if (statusEl) statusEl.textContent = 'Uploading ' + file.name + '...';
            const formData = new FormData();
            formData.append('file', file);
            const user = getUser();
            const res = await fetch('/api/upload', {
                method: 'POST',
                headers: { ...(user?.token ? { Authorization: 'Bearer ' + user.token } : {}) },
                body: formData
            });
            const data = await res.json().catch(() => ({}));
            if (res.ok && data.url) {
                textEl.value = data.url;
                if (statusEl) statusEl.textContent = 'Uploaded: ' + file.name;
                updatePreview(data.url);
            } else {
                // Fallback to Data URL if upload failed (e.g. non-admin or offline)
                if (statusEl) statusEl.textContent = 'Using local file: ' + file.name;
            }
        } catch (err) {
            console.warn('Upload error, using local reference:', err);
            if (statusEl) statusEl.textContent = 'Using local file: ' + file.name;
        }
    });
}

/* ── Init ── */
document.addEventListener('DOMContentLoaded', () => {
    if (isAdmin()) {
        const addBtn = document.getElementById('add-team-btn');
        if (addBtn) addBtn.hidden = false;
    }

    // Setup local file pickers for Add Modal
    setupLocalFilePicker('t-logo-file', 't-logo', 't-logo-status', 't-logo-preview');
    setupLocalFilePicker('t-country-logo-file', 't-country-logo', 't-country-logo-status', 't-country-logo-preview');

    // Setup local file pickers for Edit Modal
    setupLocalFilePicker('edit-t-logo-file', 'edit-t-logo', 'edit-t-logo-status', 'edit-t-logo-preview');
    setupLocalFilePicker('edit-t-country-logo-file', 'edit-t-country-logo', 'edit-t-country-logo-status', 'edit-t-country-logo-preview');

    // Search and Sort inputs
    const searchInput = document.getElementById('teams-search');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value.trim().toLowerCase();
            renderTeams();
        });
    }

    const sortSelect = document.getElementById('teams-sort');
    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            currentSort = e.target.value;
            renderTeams();
        });
    }

    // Add button
    document.getElementById('add-team-btn')?.addEventListener('click', () => {
        document.getElementById('add-team-form').reset();
        document.getElementById('t-type').value = 'National';
        const st1 = document.getElementById('t-logo-status');
        if (st1) st1.textContent = 'No local file picked';
        const st2 = document.getElementById('t-country-logo-status');
        if (st2) st2.textContent = 'No local file picked';
        const pr1 = document.getElementById('t-logo-preview');
        if (pr1) { pr1.hidden = true; pr1.innerHTML = ''; }
        const pr2 = document.getElementById('t-country-logo-preview');
        if (pr2) { pr2.hidden = true; pr2.innerHTML = ''; }
        showError('');
        openModal('addTeamModal');
    });

    document.getElementById('add-team-form')?.addEventListener('submit', (e) => { e.preventDefault(); addTeam(); });
    document.getElementById('edit-team-form')?.addEventListener('submit', (e) => { e.preventDefault(); saveEditTeam(); });
    document.getElementById('delete-team-confirm')?.addEventListener('click', confirmDelete);

    // Event delegation on grid
    document.getElementById('teams-grid')?.addEventListener('click', (e) => {
        if (e.target.closest('#retry-load')) { loadTeams(); return; }
        const btn = e.target.closest('[data-action]');
        if (!btn) return;
        const team = allTeams.find(t => t.teamName === btn.dataset.team);
        if (!team) return;
        if (btn.dataset.action === 'roster') {
            window.location.href = 'roster.html?team=' + encodeURIComponent(team.teamName);
        }
        if (btn.dataset.action === 'edit') openEditModal(team);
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
        const countLbl = document.getElementById('team-count-label');
        if (countLbl) countLbl.textContent = 'Teams could not be loaded.';
        grid.innerHTML = '<div class="state"><h3>Could not load teams</h3>' +
            '<p>Check that the server is running (python app.py), then try again.</p>' +
            '<button type="button" class="btn btn-p btn-sm" id="retry-load">Try again</button></div>';
    }
}

/* ── Render ── */
function rosterFor(teamName) { return allPlayers.filter(p => p.teamName === teamName); }

function renderTeams() {
    const grid = document.getElementById('teams-grid');
    const totalCount = allTeams.length;

    const countLbl = document.getElementById('team-count-label');
    if (countLbl) countLbl.textContent = totalCount + ' team' + (totalCount !== 1 ? 's' : '') + ' registered';

    if (!totalCount) {
        grid.innerHTML = '<div class="state"><h3>No teams registered yet</h3><p>' +
            (isAdmin() ? 'Use Add Team to register the first one.' : 'Teams will appear here once an admin adds them.') + '</p></div>';
        return;
    }

    // Filter by search query
    let filtered = allTeams.filter(t => {
        if (!searchQuery) return true;
        const haystack = [t.teamName, t.country, t.headCoach, t.managerName, t.teamType].join(' ').toLowerCase();
        return haystack.includes(searchQuery);
    });

    // Sort teams
    filtered.sort((a, b) => {
        if (currentSort === 'team-asc') return (a.teamName || '').localeCompare(b.teamName || '');
        if (currentSort === 'team-desc') return (b.teamName || '').localeCompare(a.teamName || '');
        if (currentSort === 'country-asc') return (a.country || '').localeCompare(b.country || '');
        if (currentSort === 'coach-asc') return (a.headCoach || '').localeCompare(b.headCoach || '');
        return 0;
    });

    if (!filtered.length) {
        grid.innerHTML = '<div class="teams-empty-state"><b>No teams match your search</b><p>Try searching for a different team, country or coach.</p></div>';
        return;
    }

    const admin = isAdmin();
    const usersIcon = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="9" cy="8" r="3.4"/><path d="M2.5 19.5c0-3.4 2.9-5.5 6.5-5.5s6.5 2.1 6.5 5.5V20h-13v-.5Z"/><circle cx="17.2" cy="9" r="2.6"/><path d="M16.6 14.2c3 0 4.9 1.7 4.9 4.6V20h-4.4v-1.2c0-1.7-.6-3.2-1.8-4.4.4-.1.8-.2 1.3-.2Z"/></svg>';
    const editIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>';
    const trashIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l.8 12.5h9.4L17.5 7M10 11v5.5M14 11v5.5"/></svg>';

    grid.innerHTML = filtered.map(t => {
        const typeLabel = (t.teamType || 'National') + ' Team';
        const squadCount = rosterFor(t.teamName).length;
        const bannerFlag = flagUrl(t);

        return '<article class="team-card" data-team="' + esc(t.teamName) + '">' +
            '<div class="card-hero">' +
                (bannerFlag ? '<img class="hero-flag" src="' + esc(bannerFlag) + '" alt="" aria-hidden="true" loading="lazy">' : '') +
                '<span class="kind">' + esc(typeLabel) + '</span>' +
                (admin ? '<div class="tools">' +
                    '<button class="ib ed" type="button" data-action="edit" data-team="' + esc(t.teamName) + '" aria-label="Edit ' + esc(t.teamName) + '" title="Edit team">' + editIcon + '</button>' +
                    '<button class="ib rm" type="button" data-action="delete" data-team="' + esc(t.teamName) + '" aria-label="Delete ' + esc(t.teamName) + '" title="Delete team">' + trashIcon + '</button>' +
                '</div>' : '') +
            '</div>' +
            '<div class="card-medal-wrap">' +
                '<span class="card-medal">' + crestImg(t) + '</span>' +
            '</div>' +
            '<div class="card-body">' +
                '<div class="card-name-group">' +
                    '<h3 class="team-title">' + esc(t.teamName) + '</h3>' +
                    '<div class="ctry-row">' +
                        flagImg(t) +
                        '<span class="ctry-name">' + esc(t.country) + '</span>' +
                    '</div>' +
                '</div>' +
                '<div class="facts">' +
                    '<div>' +
                        '<small>COUNTRY</small>' +
                        '<b>' + esc(t.country) + '</b>' +
                    '</div>' +
                    '<div>' +
                        '<small>HEAD COACH</small>' +
                        '<b>' + (t.headCoach ? esc(t.headCoach) : '<span class="text-muted">Not listed</span>') + '</b>' +
                    '</div>' +
                '</div>' +
                '<button class="view btn-view-roster" type="button" data-action="roster" data-team="' + esc(t.teamName) + '">' +
                    '<span>' + usersIcon + 'View Roster</span>' +
                    '<span class="roster-squad-tag">' + squadCount + ' Players</span>' +
                '</button>' +
            '</div>' +
        '</article>';
    }).join('');
}

/* ── Add Team ── */
async function addTeam() {
    const payload = {
        teamName:    document.getElementById('t-name').value.trim(),
        country:     document.getElementById('t-country').value.trim(),
        teamType:    document.getElementById('t-type').value || 'National',
        headCoach:   document.getElementById('t-coach').value.trim(),
        managerName: document.getElementById('t-manager').value.trim(),
        teamLogo:    document.getElementById('t-logo').value.trim(),
        countryLogo: document.getElementById('t-country-logo').value.trim()
    };
    if (!payload.teamName || !payload.country) {
        showError('Team Name and Country are required.');
        return;
    }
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

/* ── Edit Team ── */
function openEditModal(team) {
    document.getElementById('edit-t-original-name').value = team.teamName || '';
    document.getElementById('edit-t-name').value = team.teamName || '';
    document.getElementById('edit-t-country').value = team.country || '';
    document.getElementById('edit-t-type').value = team.teamType || 'National';
    document.getElementById('edit-t-coach').value = team.headCoach || '';
    document.getElementById('edit-t-manager').value = team.managerName || '';
    document.getElementById('edit-t-logo').value = team.teamLogo || '';
    document.getElementById('edit-t-country-logo').value = team.countryLogo || '';

    const st1 = document.getElementById('edit-t-logo-status');
    if (st1) st1.textContent = team.teamLogo ? 'Current: ' + team.teamLogo.split('/').pop() : 'No local file picked';
    const pr1 = document.getElementById('edit-t-logo-preview');
    if (pr1) {
        if (team.teamLogo) {
            pr1.hidden = false;
            pr1.innerHTML = '<img src="' + esc(team.teamLogo) + '" alt="" width="32" height="32">';
        } else {
            pr1.hidden = true; pr1.innerHTML = '';
        }
    }

    const st2 = document.getElementById('edit-t-country-logo-status');
    if (st2) st2.textContent = team.countryLogo ? 'Current: ' + team.countryLogo.split('/').pop() : 'No local file picked';
    const pr2 = document.getElementById('edit-t-country-logo-preview');
    if (pr2) {
        if (team.countryLogo) {
            pr2.hidden = false;
            pr2.innerHTML = '<img src="' + esc(team.countryLogo) + '" alt="" width="32" height="32">';
        } else {
            pr2.hidden = true; pr2.innerHTML = '';
        }
    }

    showEditError('');
    openModal('editTeamModal');
}

async function saveEditTeam() {
    const origName = document.getElementById('edit-t-original-name').value;
    const payload = {
        teamName:    document.getElementById('edit-t-name').value.trim(),
        country:     document.getElementById('edit-t-country').value.trim(),
        teamType:    document.getElementById('edit-t-type').value || 'National',
        headCoach:   document.getElementById('edit-t-coach').value.trim(),
        managerName: document.getElementById('edit-t-manager').value.trim(),
        teamLogo:    document.getElementById('edit-t-logo').value.trim(),
        countryLogo: document.getElementById('edit-t-country-logo').value.trim()
    };
    if (!payload.teamName || !payload.country) {
        showEditError('Team Name and Country are required.');
        return;
    }
    const btn = document.getElementById('edit-team-submit');
    btn.disabled = true; btn.textContent = 'Saving...';
    showEditError('');
    try {
        const res = await fetch('/api/teams/' + encodeURIComponent(origName), {
            method: 'PUT',
            headers: authHeaders(),
            body: JSON.stringify(payload)
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
            showEditError(data.error || 'Could not save team changes.');
            return;
        }
        toast(payload.teamName + ' updated.');
        closeModal('editTeamModal');
        await loadTeams();
    } catch {
        showEditError('Could not reach the server.');
    } finally {
        btn.disabled = false; btn.textContent = 'Save Changes';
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
        await loadTeams();
    } catch {
        closeModal('deleteTeamModal');
        toast('Could not reach the server.', 'error');
    } finally {
        btn.disabled = false;
    }
}
