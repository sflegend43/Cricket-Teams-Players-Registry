// roster.js: Dedicated Team Roster Page
// Real-time squad search, role filtering, sorting, featured player panel, and CSV export.

const { getUser, esc, toast } = window.CricketShell;

let currentTeam = null;
let squadPlayers = [];
let selectedPlayer = null;
let searchQuery = '';
let activeRoleFilter = 'all';
let currentSort = 'name-asc';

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

const ROLE_LABEL = {
    Batsman: 'Batsman',
    Bowler: 'Bowler',
    AllRounder: 'All-Rounder',
    WicketKeeper: 'Wicket-Keeper'
};

const BATTING_POS_MAP = {
    TOP_ORDER: 'Top Order',
    MIDDLE_ORDER: 'Middle Order',
    LOWER_ORDER: 'Lower Order',
    TAIL: 'Tail'
};

function authHeaders() {
    const u = getUser();
    const token = (u && u.token) || localStorage.getItem('cricketToken') || '';
    return { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) };
}
function isAdmin() { const r = (getUser()?.role || '').toLowerCase(); return r === 'admin'; }

function getTeamParam() {
    const params = new URLSearchParams(window.location.search);
    const qTeam = params.get('team');
    if (qTeam) return decodeURIComponent(qTeam).trim();

    // Support route: /teams/<teamName>/roster
    const path = window.location.pathname;
    const match = path.match(/\/teams\/([^/]+)\/roster/i);
    if (match && match[1]) return decodeURIComponent(match[1]).trim();
    return '';
}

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

function crestImg(team) {
    const custom = (team?.teamLogo || '').trim();
    if (custom) {
        return '<img src="' + esc(custom) + '" alt="' + esc(team.teamName) + ' logo" width="56" height="56" loading="lazy" onerror="this.onerror=null;this.parentElement.className=\'team-crest-badge empty-crest\';this.remove();">';
    }
    const defaultUrl = teamCrestUrl(team?.teamName);
    if (defaultUrl) {
        return '<img src="' + esc(defaultUrl) + '" alt="' + esc(team.teamName) + ' official crest" width="56" height="56" loading="lazy" onerror="this.onerror=null;this.parentElement.className=\'team-crest-badge empty-crest\';this.remove();">';
    }
    return '';
}

/* ── Init ── */
document.addEventListener('DOMContentLoaded', () => {
    if (isAdmin()) {
        const addBtn = document.getElementById('btn-roster-add-player');
        if (addBtn) addBtn.hidden = false;
    }

    // Controls
    document.getElementById('roster-search')?.addEventListener('input', (e) => {
        searchQuery = e.target.value.trim().toLowerCase();
        renderRosterTable();
    });

    document.getElementById('roster-sort')?.addEventListener('change', (e) => {
        currentSort = e.target.value;
        renderRosterTable();
    });

    // Role filter tabs
    document.querySelectorAll('.roster-role-pills .role-pill').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.roster-role-pills .role-pill').forEach(b => {
                b.classList.remove('active');
                b.setAttribute('aria-selected', 'false');
            });
            btn.classList.add('active');
            btn.setAttribute('aria-selected', 'true');
            activeRoleFilter = btn.dataset.role;
            renderRosterTable();
        });
    });

    // Export CSV
    document.getElementById('btn-export-csv')?.addEventListener('click', exportRosterCSV);

    // Featured player modal view button
    document.getElementById('feat-btn-modal')?.addEventListener('click', () => {
        if (selectedPlayer) openPlayerModal(selectedPlayer);
    });

    // Modal close
    document.getElementById('closeDetailModal')?.addEventListener('click', closePlayerModal);
    document.getElementById('playerDetailModal')?.addEventListener('click', (e) => {
        if (e.target.id === 'playerDetailModal') closePlayerModal();
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closePlayerModal();
            closeAddModal();
        }
    });

    // Admin Add Player modal
    document.getElementById('btn-roster-add-player')?.addEventListener('click', () => {
        openAddModal();
    });
    document.getElementById('add-player-form')?.addEventListener('submit', (e) => {
        e.preventDefault();
        saveAddPlayer();
    });

    // Close buttons for modals
    document.addEventListener('click', (e) => {
        const closer = e.target.closest('[data-close]');
        if (closer) {
            const m = document.getElementById(closer.dataset.close);
            if (m) m.classList.remove('active');
        }
    });

    loadRosterPage();
});

/* ── Load Data ── */
async function loadRosterPage() {
    const rawTeamParam = getTeamParam();
    if (!rawTeamParam) {
        showErrorState('No team specified', 'Please select a team from the Teams Directory to view its roster.');
        return;
    }

    try {
        const [teamsRes, playersRes] = await Promise.all([
            fetch('/api/teams', { headers: authHeaders() }),
            fetch('/api/players', { headers: authHeaders() })
        ]);

        if (!teamsRes.ok || !playersRes.ok) throw new Error('API response failed');

        const allTeams = await teamsRes.json();
        const allPlayers = await playersRes.json();

        // Match team by exact name or substring
        const paramLower = rawTeamParam.toLowerCase();
        let matchedTeam = allTeams.find(t => t.teamName.toLowerCase() === paramLower);
        if (!matchedTeam) {
            matchedTeam = allTeams.find(t => t.country.toLowerCase() === paramLower || t.teamName.toLowerCase().includes(paramLower));
        }

        if (!matchedTeam) {
            showErrorState('Team Not Found', 'Could not find a registered team matching "' + esc(rawTeamParam) + '".');
            return;
        }

        currentTeam = matchedTeam;

        // Filter players belonging to this team
        squadPlayers = allPlayers.filter(p => {
            if (!p.teamName) return false;
            const pTeam = p.teamName.toLowerCase();
            return pTeam === matchedTeam.teamName.toLowerCase() ||
                   pTeam === matchedTeam.country.toLowerCase() ||
                   (matchedTeam.country && p.playerNationality && p.playerNationality.toLowerCase() === matchedTeam.country.toLowerCase());
        });

        renderTeamHeader();
        updateRoleCounts();

        // Select first player as featured by default
        if (squadPlayers.length > 0) {
            selectedPlayer = squadPlayers[0];
            renderFeaturedPlayer(selectedPlayer);
        } else {
            renderFeaturedPlayer(null);
        }

        renderRosterTable();

    } catch (err) {
        console.error(err);
        showErrorState('Could Not Load Roster', 'Unable to fetch squad data. Please check your connection or server status.');
    }
}

function showErrorState(title, message) {
    document.getElementById('roster-team-title').textContent = title;
    document.getElementById('roster-team-country').textContent = '—';
    document.getElementById('roster-head-coach').textContent = '—';
    document.getElementById('roster-squad-size').textContent = '0 Players';
    const tbody = document.getElementById('roster-tbody');
    tbody.innerHTML = '<tr><td colspan="5" class="table-empty-cell">' +
        '<h3>' + esc(title) + '</h3>' +
        '<p>' + esc(message) + '</p>' +
        '<a href="teams.html" class="btn btn-p btn-sm" style="display:inline-flex;margin-top:12px;">Back to Teams Directory</a>' +
    '</td></tr>';
}

/* ── Render Team Header ── */
function renderTeamHeader() {
    if (!currentTeam) return;

    document.title = 'Cricket Registry | ' + currentTeam.teamName + ' Roster';
    document.getElementById('roster-team-title').textContent = currentTeam.teamName;
    document.getElementById('roster-team-type').textContent = (currentTeam.teamType || 'National') + ' Team';
    document.getElementById('roster-team-country').textContent = currentTeam.country || '—';
    document.getElementById('roster-head-coach').textContent = currentTeam.headCoach || 'Not listed';

    const mgrPill = document.getElementById('roster-manager-pill');
    if (currentTeam.managerName) {
        mgrPill.style.display = '';
        document.getElementById('roster-manager-name').textContent = currentTeam.managerName;
    } else {
        mgrPill.style.display = 'none';
    }

    document.getElementById('roster-squad-size').textContent = squadPlayers.length + ' Players';

    // Crest emblem
    const crestBox = document.getElementById('roster-team-crest');
    const crestHtml = crestImg(currentTeam);
    if (crestHtml) {
        crestBox.className = 'team-crest-badge';
        crestBox.innerHTML = crestHtml;
    } else {
        crestBox.className = 'team-crest-badge empty-crest';
        crestBox.innerHTML = '';
    }

    // Country flag
    const flagWrap = document.getElementById('roster-flag-wrap');
    const fUrl = flagUrl(currentTeam);
    if (fUrl) {
        flagWrap.innerHTML = '<img class="mini-flag" src="' + esc(fUrl) + '" alt="" width="22" height="15" loading="lazy">';
    } else {
        flagWrap.innerHTML = '';
    }
}

/* ── Role Counts ── */
function updateRoleCounts() {
    const counts = { all: squadPlayers.length, Batsman: 0, Bowler: 0, AllRounder: 0, WicketKeeper: 0 };
    squadPlayers.forEach(p => {
        if (counts[p.playerRole] !== undefined) counts[p.playerRole]++;
    });
    document.getElementById('role-count-all').textContent = counts.all;
    document.getElementById('role-count-batsman').textContent = counts.Batsman;
    document.getElementById('role-count-bowler').textContent = counts.Bowler;
    document.getElementById('role-count-allrounder').textContent = counts.AllRounder;
    document.getElementById('role-count-wicketkeeper').textContent = counts.WicketKeeper;
}

/* ── Render Featured Player ── */
function renderFeaturedPlayer(p) {
    if (!p) {
        document.getElementById('feat-name').textContent = 'No Player Selected';
        document.getElementById('feat-team-ctry').textContent = currentTeam?.teamName || '';
        document.getElementById('feat-portrait').src = 'dummy.png';
        document.getElementById('feat-dob').textContent = '—';
        document.getElementById('feat-bat-style').textContent = '—';
        document.getElementById('feat-bowl-style').textContent = '—';
        document.getElementById('feat-bat-pos').textContent = '—';
        document.getElementById('feat-matches').textContent = '0';
        document.getElementById('feat-runs').textContent = '0';
        document.getElementById('feat-wickets').textContent = '0';
        document.getElementById('feat-btn-modal').disabled = true;
        return;
    }

    selectedPlayer = p;
    document.getElementById('feat-btn-modal').disabled = false;

    // Portrait
    const portraitImg = document.getElementById('feat-portrait');
    const pic = p.playerPic && p.playerPic !== 'dummy.png' && p.playerPic !== 'undefined' ? p.playerPic : 'dummy.png';
    portraitImg.src = pic;
    portraitImg.onerror = () => { portraitImg.onerror = null; portraitImg.src = 'dummy.png'; };

    // Role badge
    const badge = document.getElementById('feat-role-badge');
    badge.textContent = ROLE_LABEL[p.playerRole] || p.playerRole || 'Player';
    badge.className = 'role-badge role-' + (p.playerRole || '').toLowerCase();

    // Text & info
    document.getElementById('feat-name').textContent = p.playerName;
    document.getElementById('feat-team-ctry').textContent = (p.teamName || currentTeam?.teamName || '') + (p.playerNationality ? ' • ' + p.playerNationality : '');

    document.getElementById('feat-dob').textContent = p.playerDOB || 'Not listed';
    document.getElementById('feat-bat-style').textContent = p.battingStyle || '—';
    document.getElementById('feat-bowl-style').textContent = p.bowlingStyle || '—';

    const posCode = p.battingPosition || p.battingOrder;
    document.getElementById('feat-bat-pos').textContent = BATTING_POS_MAP[posCode] || posCode || 'Middle Order';

    document.getElementById('feat-matches').textContent = p.matchesPlayed || '0';
    document.getElementById('feat-runs').textContent = p.runsScored || '0';
    document.getElementById('feat-wickets').textContent = p.wicketsTaken || '0';
}

/* ── Render Roster Table ── */
function renderRosterTable() {
    const tbody = document.getElementById('roster-tbody');

    // Filter
    let filtered = squadPlayers.filter(p => {
        if (activeRoleFilter !== 'all' && p.playerRole !== activeRoleFilter) return false;
        if (searchQuery) {
            const haystack = [p.playerName, p.playerRole, p.battingStyle, p.bowlingStyle, p.playerNationality].join(' ').toLowerCase();
            if (!haystack.includes(searchQuery)) return false;
        }
        return true;
    });

    // Sort
    filtered.sort((a, b) => {
        if (currentSort === 'name-asc') return (a.playerName || '').localeCompare(b.playerName || '');
        if (currentSort === 'name-desc') return (b.playerName || '').localeCompare(a.playerName || '');
        if (currentSort === 'role') return (a.playerRole || '').localeCompare(b.playerRole || '');
        if (currentSort === 'dob') return (a.playerDOB || '').localeCompare(b.playerDOB || '');
        return 0;
    });

    document.getElementById('roster-matching-count').textContent = filtered.length;

    if (!filtered.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="table-empty-cell">' +
            '<h3>No squad players match</h3>' +
            '<p>Try adjusting your search query or selecting "All" roles.</p>' +
        '</td></tr>';
        return;
    }

    tbody.innerHTML = filtered.map(p => {
        const isSelected = selectedPlayer && selectedPlayer.playerID === p.playerID;
        const pic = p.playerPic && p.playerPic !== 'dummy.png' && p.playerPic !== 'undefined' ? p.playerPic : 'dummy.png';
        const roleLabel = ROLE_LABEL[p.playerRole] || p.playerRole || 'Player';
        const roleClass = 'role-badge-mini role-' + (p.playerRole || '').toLowerCase();

        return '<tr class="roster-tr' + (isSelected ? ' is-selected' : '') + '" data-player-id="' + esc(p.playerID) + '" tabindex="0" role="row">' +
            '<td class="td-player">' +
                '<img class="player-thumb" src="' + esc(pic) + '" alt="" width="34" height="34" loading="lazy" onerror="this.onerror=null;this.src=\'dummy.png\';">' +
                '<div class="player-name-cell">' +
                    '<b>' + esc(p.playerName) + '</b>' +
                    '<span class="sub-nat">' + esc(p.playerNationality || currentTeam?.country || '') + '</span>' +
                '</div>' +
            '</td>' +
            '<td class="td-role"><span class="' + esc(roleClass) + '">' + esc(roleLabel) + '</span></td>' +
            '<td class="td-bat">' + esc(p.battingStyle || '—') + '</td>' +
            '<td class="td-bowl">' + esc(p.bowlingStyle || '—') + '</td>' +
            '<td class="td-dob">' + esc(p.playerDOB || '—') + '</td>' +
        '</tr>';
    }).join('');

    // Attach row selection
    tbody.querySelectorAll('.roster-tr').forEach(tr => {
        const pid = tr.dataset.playerId;
        const player = squadPlayers.find(p => p.playerID === pid);
        if (!player) return;

        function pick() {
            tbody.querySelectorAll('.roster-tr').forEach(r => r.classList.remove('is-selected'));
            tr.classList.add('is-selected');
            renderFeaturedPlayer(player);
        }

        tr.addEventListener('click', pick);
        tr.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                pick();
            }
        });
    });
}

/* ── Export CSV ── */
function exportRosterCSV() {
    if (!squadPlayers.length) {
        toast('No roster data to export.', 'error');
        return;
    }

    const headers = ['Player ID', 'Name', 'Role', 'Date of Birth', 'Nationality', 'Batting Style', 'Bowling Style', 'Batting Position', 'Matches', 'Runs', 'Wickets', 'Team'];
    const rows = squadPlayers.map(p => [
        p.playerID || '',
        p.playerName || '',
        p.playerRole || '',
        p.playerDOB || '',
        p.playerNationality || '',
        p.battingStyle || '',
        p.bowlingStyle || '',
        BATTING_POS_MAP[p.battingPosition] || p.battingPosition || '',
        p.matchesPlayed || '0',
        p.runsScored || '0',
        p.wicketsTaken || '0',
        p.teamName || currentTeam?.teamName || ''
    ]);

    const csvContent = [
        headers.join(','),
        ...rows.map(r => r.map(val => '"' + String(val).replace(/"/g, '""') + '"').join(','))
    ].join('\r\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    const safeName = (currentTeam?.teamName || 'Team').toLowerCase().replace(/[^a-z0-9]/g, '_');
    link.href = url;
    link.download = safeName + '_roster.csv';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    toast('Roster exported successfully as CSV.');
}

/* ── Modal Helpers ── */
function openModal(id) {
    const m = document.getElementById(id);
    if (!m) return;
    m.classList.add('active');
    m.querySelector('input:not([type="hidden"]), select, button.btn-d, button.modal-close')?.focus();
}
function closeModal(id) {
    const m = document.getElementById(id);
    if (m) m.classList.remove('active');
}

/* ── Detailed Player Modal ── */
function detailedPlayerCard(p) {
    const pic = p.playerPic && p.playerPic !== 'undefined' && p.playerPic !== 'null' ? p.playerPic : 'dummy.png';
    const role = p.playerRole || 'Batsman';
    const label = ROLE_LABEL[role] || role || 'Player';
    const posLabel = BATTING_POS_MAP[p.battingPosition || p.battingOrder] || p.battingPosition || 'Middle Order';
    const dob = p.playerDOB || '—';
    const bat = p.battingStyle || '—';
    const bowl = p.bowlingStyle || '—';

    let statsMeta = '';
    if (p.matchesPlayed || p.runsScored || p.wicketsTaken) {
        statsMeta = '<span class="who-stat">' + (p.matchesPlayed || 0) + 'M · ' + (p.runsScored || 0) + 'R · ' + (p.wicketsTaken || 0) + 'W</span>';
    }

    const crestUri = (currentTeam?.teamLogo || '').trim() || teamCrestUrl(currentTeam?.teamName || p.teamName);
    const flagUri = flagUrl(p.playerNationality || currentTeam?.country);

    return '<article class="card detail-player-card" data-player-id="' + esc(p.playerID) + '">' +
        '<div class="top">' +
            '<div class="photo">' +
                '<img class="pc-img' + (pic === 'dummy.png' ? ' is-fallback' : '') + '" src="' + esc(pic) + '" alt="' + esc(p.playerName) + '" loading="lazy" width="400" height="500" ' +
                    'onerror="this.onerror=null;this.src=\'dummy.png\';this.classList.add(\'is-fallback\')">' +
                '<span class="role">' + esc(label) + '</span>' +
            '</div>' +
            '<div class="facts">' +
                '<h3 class="facts-name">' + esc(p.playerName) + '</h3>' +
                '<div class="country">' +
                    (flagUri ? '<span class="flag"><img src="' + esc(flagUri) + '" alt="" width="22" height="15"></span>' : '') +
                    '<span>' + esc(p.playerNationality || currentTeam?.country || '') + '</span>' +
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
            (crestUri ? '<div class="who-crest"><img src="' + esc(crestUri) + '" alt="" width="38" height="38" loading="lazy" onerror="this.onerror=null;this.parentElement.style.display=\'none\'"></div>' : '') +
            '<div class="who">' +
                '<div class="who-team">' + esc(p.teamName || currentTeam?.teamName || '') + '</div>' +
                '<div class="who-type"><span class="kind-dot"></span>' + esc((currentTeam?.teamType || 'National') + ' Team') + (statsMeta ? ' &bull; ' + statsMeta : '') + '</div>' +
            '</div>' +
        '</div>' +
    '</article>';
}

function openPlayerModal(p) {
    const content = document.getElementById('player-modal-content');
    if (content) content.innerHTML = detailedPlayerCard(p);
    openModal('playerCardModal');
}

function closePlayerModal() {
    closeModal('playerCardModal');
}

/* ── Quick Add Player Modal (Admin) ── */
function openAddModal() {
    const m = document.getElementById('addPlayerModal');
    document.getElementById('add-player-form').reset();
    document.getElementById('ap-error').textContent = '';
    m.classList.add('active');
}
function closeAddModal() {
    document.getElementById('addPlayerModal')?.classList.remove('active');
}

async function saveAddPlayer() {
    if (!currentTeam) return;
    const name = document.getElementById('ap-name').value.trim();
    if (!name) return;

    const payload = {
        playerName: name,
        playerRole: document.getElementById('ap-role').value,
        playerDOB: document.getElementById('ap-dob').value || '1995-01-01',
        playerNationality: currentTeam.country,
        teamName: currentTeam.teamName,
        battingStyle: document.getElementById('ap-bat').value,
        bowlingStyle: document.getElementById('ap-bowl').value.trim() || 'Right-arm Medium',
        battingPosition: document.getElementById('ap-pos').value,
        playerPic: document.getElementById('ap-pic').value.trim() || 'dummy.png'
    };

    const btn = document.getElementById('ap-submit');
    btn.disabled = true;
    try {
        const res = await fetch('/api/players', {
            method: 'POST',
            headers: authHeaders(),
            body: JSON.stringify(payload)
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
            document.getElementById('ap-error').textContent = data.error || 'Failed to add player';
            return;
        }
        toast(payload.playerName + ' added to ' + currentTeam.teamName);
        closeAddModal();
        await loadRosterPage();
    } catch {
        document.getElementById('ap-error').textContent = 'Server connection error.';
    } finally {
        btn.disabled = false;
    }
}
