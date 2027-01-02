// logic.js: Cricket Registry Dashboard Controller
document.addEventListener('DOMContentLoaded', () => {
    loadUser();
    loadDashboardStats();
    setupDashboardModals();
});

function loadUser() {
    const userStr = localStorage.getItem('cricketUser');
    if (!userStr) {
        window.location.href = 'login.html';
        return;
    }
    const user = JSON.parse(userStr);
    const fullName = user.fullname || 'User';
    const firstName = fullName.trim().split(' ')[0] || fullName;

    // Greeting heading
    const dashNameEl = document.getElementById('dash-user-name');
    if (dashNameEl) dashNameEl.textContent = firstName;

    // Navbar user chip (if present)
    const nameEl = document.getElementById('user-name-display');
    const roleEl = document.getElementById('user-role-display');
    const avatarEl = document.getElementById('user-avatar');
    if (nameEl) nameEl.textContent = fullName;
    if (roleEl) roleEl.textContent = user.role || 'Fan';
    if (avatarEl) avatarEl.textContent = fullName[0].toUpperCase();
}

async function loadDashboardStats() {
    const userStr = localStorage.getItem('cricketUser');
    if (!userStr) return;
    let parsed = null;
    try { parsed = JSON.parse(userStr); } catch { parsed = null; }
    const token = localStorage.getItem('cricketToken') || (parsed && parsed.token) || '';

    try {
        const res = await fetch('/api/stats/overview', {
            headers: token ? { 'Authorization': 'Bearer ' + token } : {}
        });
        if (res.status === 401) {
            localStorage.removeItem('cricketUser');
            localStorage.removeItem('cricketToken');
            window.location.href = 'login.html';
            return;
        }
        if (!res.ok) throw new Error('Stats request failed');
        if (res.ok) {
            const data = await res.json();
            const players = data.players != null ? Number(data.players) : 0;
            const teams = data.teams != null ? Number(data.teams) : 0;
            const squads = data.squads != null ? Number(data.squads) : 0;
            const series = data.series != null ? Number(data.series) : 0;

            // 1. Update KPI Card numbers
            setElText('stat-players', players);
            setElText('stat-teams', teams);
            setElText('stat-squads', squads);
            setElText('stat-series', series);

            // 2. Update Legend numbers
            setElText('leg-players', players);
            setElText('leg-teams', teams);
            setElText('leg-squads', squads);
            setElText('leg-series', series);

            // 3. Update Chart Text Values
            setElText('val-players', players);
            setElText('val-teams', teams);
            setElText('val-squads', squads);
            setElText('val-series', series);

            // 4. Update SVG bar heights dynamically
            // Baseline y=181, Top y=10 (max 300 scale -> 171px range => 0.57px per unit)
            const updateBar = (barId, val) => {
                const bar = document.getElementById(barId);
                if (!bar) return;
                const h = Math.max(3, Math.min(171, Math.round((val / 300) * 171)));
                const y = 181 - h;
                bar.setAttribute('y', y);
                bar.setAttribute('height', h);
            };

            updateBar('bar-players', players);
            updateBar('bar-teams', teams);
            updateBar('bar-squads', squads);
            updateBar('bar-series', series);
        }
    } catch (e) {
        console.error('Failed to load dashboard stats', e);
        showStatsError();
    }
}

function showStatsError() {
    ['stat-players', 'stat-teams', 'stat-squads', 'stat-series',
     'leg-players', 'leg-teams', 'leg-squads', 'leg-series',
     'val-players', 'val-teams', 'val-squads', 'val-series'].forEach(id => setElText(id, '—'));
}

function setElText(id, val) {
    const el = document.getElementById(id);
    if (el) el.textContent = val != null ? val : '-';
}

/* ── Modal Handling ── */
function openModal(id) {
    const m = document.getElementById(id);
    if (!m) return;
    m.classList.add('active');
    const closeBtn = m.querySelector('.modal-close');
    if (closeBtn) closeBtn.focus();
}

function closeModal(id) {
    const m = document.getElementById(id);
    if (!m) return;
    m.classList.remove('active');
}

function esc(str) {
    return String(str == null ? '' : str)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

function setupDashboardModals() {
    // KPI card click actions
    const kpiPlayers = document.getElementById('kpi-players');
    if (kpiPlayers) {
        kpiPlayers.style.cursor = 'pointer';
        kpiPlayers.addEventListener('click', () => { window.location.href = 'players.html'; });
    }

    const kpiTeams = document.getElementById('kpi-teams');
    if (kpiTeams) {
        kpiTeams.style.cursor = 'pointer';
        kpiTeams.addEventListener('click', () => { window.location.href = 'teams.html'; });
    }

    const kpiSquads = document.getElementById('kpi-squads');
    if (kpiSquads) {
        kpiSquads.style.cursor = 'pointer';
        kpiSquads.addEventListener('click', () => {
            openModal('squadsModal');
            loadSquadsList();
        });
    }

    const kpiSeries = document.getElementById('kpi-series');
    if (kpiSeries) {
        kpiSeries.style.cursor = 'pointer';
        kpiSeries.addEventListener('click', () => {
            openModal('seriesModal');
            loadSeriesList();
        });
    }

    // Top navbar Series link handler
    document.addEventListener('click', (e) => {
        const seriesNav = e.target.closest('a[href*="#seriesModal"]');
        if (seriesNav) {
            e.preventDefault();
            openModal('seriesModal');
            loadSeriesList();
            return;
        }

        const closer = e.target.closest('[data-close]');
        if (closer) {
            closeModal(closer.dataset.close);
            return;
        }

        if (e.target.classList.contains('modal-overlay')) {
            e.target.classList.remove('active');
        }
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active'));
        }
    });
}

async function loadSquadsList() {
    const listEl = document.getElementById('squads-list');
    if (!listEl) return;
    listEl.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading squads...</p></div>';

    const userStr = localStorage.getItem('cricketUser');
    const token = localStorage.getItem('cricketToken') || (userStr ? JSON.parse(userStr).token : '') || '';

    try {
        const res = await fetch('/api/squads', {
            headers: token ? { 'Authorization': 'Bearer ' + token } : {}
        });
        if (!res.ok) throw new Error('Failed to fetch squads');
        const squads = await res.json();
        if (!squads.length) {
            listEl.innerHTML = '<div class="state"><p>No squads registered yet.</p></div>';
            return;
        }

        listEl.innerHTML = squads.map(s => `
            <div class="modal-card-item">
                <div>
                    <h4>${esc(s.squadName)}</h4>
                    <p>${esc(s.teamName)} (${esc(s.country || 'International')})</p>
                </div>
                <div class="modal-meta-row">
                    <span>${esc(s.format || 'All-Format')} &bull; ${s.playerCount || 25} Players</span>
                    <a href="roster.html?team=${encodeURIComponent(s.teamName || '')}" class="btn btn-sm btn-o" style="padding: 4px 10px; font-size: 11px;">View Roster &rarr;</a>
                </div>
            </div>
        `).join('');
    } catch (e) {
        console.error('Failed to load squads', e);
        listEl.innerHTML = '<div class="state"><p>Could not load squads. Try again later.</p></div>';
    }
}

async function loadSeriesList() {
    const listEl = document.getElementById('series-list');
    if (!listEl) return;
    listEl.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading series...</p></div>';

    const userStr = localStorage.getItem('cricketUser');
    const token = localStorage.getItem('cricketToken') || (userStr ? JSON.parse(userStr).token : '') || '';

    try {
        const res = await fetch('/api/series', {
            headers: token ? { 'Authorization': 'Bearer ' + token } : {}
        });
        if (!res.ok) throw new Error('Failed to fetch series');
        const series = await res.json();
        if (!series.length) {
            listEl.innerHTML = '<div class="state"><p>No series registered yet.</p></div>';
            return;
        }

        listEl.innerHTML = series.map(s => {
            const statusClass = (s.seriesType || '').toLowerCase();
            return `
                <div class="modal-card-item">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;">
                        <h4>${esc(s.seriesName)}</h4>
                        <span class="pill-status ${esc(statusClass)}">${esc(s.seriesType || 'Series')}</span>
                    </div>
                    <p style="margin-top: 4px;">${esc(s.seriesType || 'Series')} &bull; ${s.teamsCount || 0} teams</p>
                    <div class="modal-meta-row">
                        <span>${s.teamsCount || 0} Teams &bull; Series #${esc(String(s.seriesID))}</span>
                        <span style="color: var(--accent); font-weight: 600;">${s.isFavorite ? 'Your team is enrolled' : ''}</span>
                    </div>
                </div>
            `;
        }).join('');
    } catch (e) {
        console.error('Failed to load series', e);
        listEl.innerHTML = '<div class="state"><p>Could not load series. Try again later.</p></div>';
    }
}

function logout() {
    localStorage.removeItem('cricketUser');
    window.location.href = 'login.html';
}

// Global hook for modal access
window.openSeriesModal = () => {
    openModal('seriesModal');
    loadSeriesList();
};
window.openSquadsModal = () => {
    openModal('squadsModal');
    loadSquadsList();
};

// Live refresh hook for change polling (shell.js)
window.CricketRefresh = () => {
    loadDashboardStats();
    const sm = document.getElementById('squadsModal');
    if (sm && sm.classList.contains('active')) loadSquadsList();
    const smr = document.getElementById('seriesModal');
    if (smr && smr.classList.contains('active')) loadSeriesList();
};
