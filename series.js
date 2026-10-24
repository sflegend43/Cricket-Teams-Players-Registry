// series.js: Tournaments & Series Management
// Enables creating tournaments/series with total teams, selecting squads from team rosters,
// and tagging statuses: Running (Live), Upcoming, Finished.

(function () {
    'use strict';

    const { getUser, esc, toast } = window.CricketShell;

    let allSeries = [];
    let allTeams = [];
    let activeStatusFilter = 'all';
    let searchQuery = '';
    let formatFilter = '';
    let currentSort = 'id-desc';

    let currentEditingId = null;
    let pendingDelete = null;

    // Squad selection state
    let activeSquadModalData = {
        seriesId: null,
        seriesName: '',
        teamName: '',
        roster: [],
        selectedIds: new Set(),
        activeRoleFilter: 'all',
        playerSearch: ''
    };

    // Squad view modal state
    let activeSquadViewData = {
        seriesId: null,
        series: null,
        activeTeamName: ''
    };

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
        return {
            'Content-Type': 'application/json',
            'Authorization': token ? `Bearer ${token}` : ''
        };
    }

    function getTeamCrest(teamName, customLogo) {
        if (customLogo && customLogo.trim()) return customLogo.trim();
        const key = (teamName || '').toLowerCase().trim();
        return TEAM_CREST_MAP[key] || 'dummy.png';
    }

    function getCountryFlag(country, customCountryLogo) {
        if (customCountryLogo && customCountryLogo.trim()) return customCountryLogo.trim();
        const key = (country || '').toLowerCase().trim();
        const code = COUNTRY_CODE[key];
        return code ? `https://flagcdn.com/w80/${code}.png` : 'dummy.png';
    }

    function getRoleBadgeClass(role) {
        const r = (role || '').toLowerCase();
        if (r.includes('bat')) return 'badge-role-batsman';
        if (r.includes('bowl')) return 'badge-role-bowler';
        if (r.includes('all')) return 'badge-role-allrounder';
        if (r.includes('keep') || r.includes('wk')) return 'badge-role-keeper';
        return 'badge-role-batsman';
    }

    function openModal(id) {
        const el = document.getElementById(id);
        if (el) {
            el.classList.add('active');
            el.classList.add('open');
            document.body.style.overflow = 'hidden';
        }
    }

    function closeModal(id) {
        const el = document.getElementById(id);
        if (el) {
            el.classList.remove('active');
            el.classList.remove('open');
            if (!document.querySelector('.modal-overlay.active, .modal-overlay.open')) {
                document.body.style.overflow = '';
            }
        }
    }

    // Initialize UI & load data
    async function init() {
        const user = getUser();
        const role = (user && user.role ? user.role.toLowerCase() : 'fan');
        const isAdmin = role === 'admin';
        const isManager = role === 'manager';

        // Toggle admin buttons
        document.querySelectorAll('.admin-only').forEach(el => {
            el.hidden = !isAdmin;
        });

        setupEventListeners();
        await Promise.all([loadTeams(), loadSeries()]);
    }

    function setupEventListeners() {
        // Status filter tabs on KPI bar
        const kpiChips = document.querySelectorAll('.series-kpi-chip');
        kpiChips.forEach(chip => {
            chip.addEventListener('click', () => {
                kpiChips.forEach(c => c.classList.remove('active'));
                chip.classList.add('active');
                activeStatusFilter = chip.dataset.status;
                renderSeriesGrid();
            });
            chip.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    chip.click();
                }
            });
        });

        // Search input
        const searchInput = document.getElementById('series-search');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                searchQuery = e.target.value.trim().toLowerCase();
                renderSeriesGrid();
            });
        }

        // Format filter
        const formatSelect = document.getElementById('series-format-filter');
        if (formatSelect) {
            formatSelect.addEventListener('change', (e) => {
                formatFilter = e.target.value;
                renderSeriesGrid();
            });
        }

        // Sort select
        const sortSelect = document.getElementById('series-sort');
        if (sortSelect) {
            sortSelect.addEventListener('change', (e) => {
                currentSort = e.target.value;
                renderSeriesGrid();
            });
        }

        // Create Series Button
        const createBtn = document.getElementById('create-series-btn');
        if (createBtn) {
            createBtn.addEventListener('click', () => {
                openCreateSeriesModal();
            });
        }

        // Series Form Submit
        const seriesForm = document.getElementById('series-form');
        if (seriesForm) {
            seriesForm.addEventListener('submit', handleSeriesFormSubmit);
        }

        // Modal Close triggers
        document.addEventListener('click', (e) => {
            const closeBtn = e.target.closest('[data-close]');
            if (closeBtn) {
                closeModal(closeBtn.dataset.close);
                return;
            }
            if (e.target.classList.contains('modal-overlay')) {
                closeModal(e.target.id);
            }
        });

        // ESC key closes modals
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                const openOverlay = document.querySelector('.modal-overlay.active, .modal-overlay.open');
                if (openOverlay) closeModal(openOverlay.id);
            }
        });

        // Delete confirmation
        const confirmDeleteBtn = document.getElementById('confirm-delete-series-btn');
        if (confirmDeleteBtn) {
            confirmDeleteBtn.addEventListener('click', handleConfirmDelete);
        }

        // Squad Selector Quick Actions
        const btnTop15 = document.getElementById('ss-btn-top15');
        if (btnTop15) {
            btnTop15.addEventListener('click', () => {
                const currentFiltered = getFilteredRoster();
                activeSquadModalData.selectedIds.clear();
                const limit = Math.min(15, currentFiltered.length);
                for (let i = 0; i < limit; i++) {
                    activeSquadModalData.selectedIds.add(currentFiltered[i].playerID);
                }
                updateSquadSelectorView();
            });
        }

        const btnSelectAll = document.getElementById('ss-btn-all');
        if (btnSelectAll) {
            btnSelectAll.addEventListener('click', () => {
                const currentFiltered = getFilteredRoster();
                currentFiltered.forEach(p => activeSquadModalData.selectedIds.add(p.playerID));
                updateSquadSelectorView();
            });
        }

        const btnClear = document.getElementById('ss-btn-clear');
        if (btnClear) {
            btnClear.addEventListener('click', () => {
                activeSquadModalData.selectedIds.clear();
                updateSquadSelectorView();
            });
        }

        // Squad search inside modal
        const ssSearch = document.getElementById('ss-player-search');
        if (ssSearch) {
            ssSearch.addEventListener('input', (e) => {
                activeSquadModalData.playerSearch = e.target.value.trim().toLowerCase();
                renderSquadRosterList();
            });
        }

        // Squad role tabs inside modal
        const roleTabs = document.querySelectorAll('#ss-role-tabs .role-tab');
        roleTabs.forEach(tab => {
            tab.addEventListener('click', () => {
                roleTabs.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                activeSquadModalData.activeRoleFilter = tab.dataset.role;
                renderSquadRosterList();
            });
        });

        // Squad Save and Draft buttons
        const btnSaveSquad = document.getElementById('ss-btn-save');
        if (btnSaveSquad) {
            btnSaveSquad.addEventListener('click', () => handleSaveSquad(true));
        }
        const btnDraftSquad = document.getElementById('ss-btn-draft');
        if (btnDraftSquad) {
            btnDraftSquad.addEventListener('click', () => handleSaveSquad(false));
        }

        // Export Squad CSV
        const btnExportCsv = document.getElementById('sv-btn-export-csv');
        if (btnExportCsv) {
            btnExportCsv.addEventListener('click', handleExportSquadCSV);
        }
    }

    async function loadTeams() {
        try {
            const res = await fetch('/api/teams', { headers: authHeaders() });
            if (!res.ok) throw new Error('Failed to load teams');
            allTeams = await res.json();
        } catch (err) {
            console.error('Error loading teams:', err);
        }
    }

    async function loadSeries() {
        const grid = document.getElementById('series-grid');
        grid.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><h3>Loading series &amp; tournaments...</h3></div>';

        try {
            const res = await fetch('/api/series', { headers: authHeaders() });
            if (!res.ok) throw new Error('Failed to fetch series');
            allSeries = await res.json();
            updateKPIs();
            renderSeriesGrid();
        } catch (err) {
            console.error('Error loading series:', err);
            grid.innerHTML = '<div class="state"><p>Could not load series. Please try again.</p></div>';
        }
    }

    function updateKPIs() {
        const total = allSeries.length;
        const running = allSeries.filter(s => s.status === 'Running').length;
        const upcoming = allSeries.filter(s => s.status === 'Upcoming').length;
        const finished = allSeries.filter(s => s.status === 'Finished').length;

        document.getElementById('kpi-all-count').textContent = total;
        document.getElementById('kpi-running-count').textContent = running;
        document.getElementById('kpi-upcoming-count').textContent = upcoming;
        document.getElementById('kpi-finished-count').textContent = finished;
    }

    function getFilteredSeries() {
        return allSeries.filter(s => {
            // Status filter
            if (activeStatusFilter !== 'all' && s.status !== activeStatusFilter) {
                return false;
            }
            // Format filter
            if (formatFilter && s.format !== formatFilter) {
                return false;
            }
            // Search query
            if (searchQuery) {
                const name = (s.seriesName || '').toLowerCase();
                const type = (s.seriesType || '').toLowerCase();
                const season = (s.season || '').toLowerCase();
                const teamMatch = (s.teams || []).some(t => (t.teamName || '').toLowerCase().includes(searchQuery));
                if (!name.includes(searchQuery) && !type.includes(searchQuery) && !season.includes(searchQuery) && !teamMatch) {
                    return false;
                }
            }
            return true;
        }).sort((a, b) => {
            if (currentSort === 'id-desc') return b.seriesID - a.seriesID;
            if (currentSort === 'id-asc') return a.seriesID - b.seriesID;
            if (currentSort === 'name-asc') return a.seriesName.localeCompare(b.seriesName);
            if (currentSort === 'name-desc') return b.seriesName.localeCompare(a.seriesName);
            if (currentSort === 'teams-desc') return (b.teamsCount || 0) - (a.teamsCount || 0);
            return 0;
        });
    }

    function renderSeriesGrid() {
        const grid = document.getElementById('series-grid');
        const list = getFilteredSeries();
        const user = getUser();
        const role = (user && user.role ? user.role.toLowerCase() : 'fan');
        const isAdmin = role === 'admin';
        const isManager = role === 'manager' || role === 'teammanager';

        if (!list.length) {
            grid.innerHTML = `
                <div class="series-empty-state">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/>
                    </svg>
                    <h3>No Series Found</h3>
                    <p>No cricket tournaments or series match your current filter criteria.</p>
                    ${isAdmin ? '<button type="button" class="btn-create-empty" onclick="window.CricketSeries.openCreateModal()">+ Create New Series</button>' : ''}
                </div>
            `;
            return;
        }

        grid.innerHTML = list.map(s => {
            const statusClass = s.status === 'Running' ? 'status-running' : (s.status === 'Finished' ? 'status-finished' : 'status-upcoming');
            const statusLabel = s.status === 'Running' ? '<span class="status-pulse-dot"></span> Running' : (s.status === 'Finished' ? '✓ Finished' : 'Upcoming');
            const teamsList = s.teams || [];

            return `
                <article class="series-card" data-id="${s.seriesID}">
                    <div class="series-card-topbar">
                        <div class="series-badge-group">
                            <span class="series-status-tag ${statusClass}">${statusLabel}</span>
                            <span class="series-format-pill">${esc(s.format)}</span>
                            <span class="series-type-pill">${esc(s.seriesType)}</span>
                        </div>
                        ${isAdmin ? `
                            <div class="series-card-admin-actions">
                                <button type="button" class="btn-card-icon edit-series-btn" data-id="${s.seriesID}" title="Edit Series" aria-label="Edit Series">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                                </button>
                                <button type="button" class="btn-card-icon del-series-btn" data-id="${s.seriesID}" title="Delete Series" aria-label="Delete Series">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                                </button>
                            </div>
                        ` : ''}
                    </div>

                    <div class="series-card-main">
                        <h3 class="series-card-title">${esc(s.seriesName)}</h3>
                        <div class="series-card-meta">
                            <span class="meta-season"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg> ${esc(s.season || '2026/27')}</span>
                            <span class="meta-teams-count"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg> ${s.teamsCount || teamsList.length} Participating Teams</span>
                        </div>
                    </div>

                    <div class="series-card-teams-strip">
                        <div class="teams-strip-title">PARTICIPATING TEAMS &amp; SQUADS:</div>
                        <div class="teams-strip-list">
                            ${teamsList.length ? teamsList.map(t => {
                                const crest = getTeamCrest(t.teamName, t.teamLogo);
                                const flag = getCountryFlag(t.country, t.countryLogo);
                                const count = t.squadCount || 0;
                                const isUserTeamManager = isManager && (user.managedTeam || '').toLowerCase() === (t.teamName || '').toLowerCase();
                                const canEditSquad = isAdmin || isUserTeamManager;

                                return `
                                    <div class="team-strip-item">
                                        <div class="team-strip-avatar">
                                            <img src="${esc(crest)}" alt="${esc(t.teamName)}" class="crest-img" onerror="this.src='dummy.png'">
                                        </div>
                                        <div class="team-strip-info">
                                            <span class="team-strip-name">${esc(t.teamName)}</span>
                                            <span class="team-strip-squad-badge ${count > 0 ? 'badge-has-squad' : 'badge-no-squad'}">
                                                ${count > 0 ? `<strong>${count}</strong> Squad Players` : 'Squad Not Selected'}
                                            </span>
                                        </div>
                                        ${canEditSquad ? `
                                            <button type="button" class="btn-strip-squad-select" data-series-id="${s.seriesID}" data-team="${esc(t.teamName)}" title="Select Squad for ${esc(t.teamName)}">
                                                <span>Select Squad</span>
                                            </button>
                                        ` : ''}
                                    </div>
                                `;
                            }).join('') : '<p class="no-teams-note">No teams assigned yet. Click Edit to add participating teams.</p>'}
                        </div>
                    </div>

                    <div class="series-card-footer">
                        <button type="button" class="btn-card-view-squads" data-series-id="${s.seriesID}">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                            <span>View Full Squads</span>
                        </button>
                        ${isAdmin ? `
                            <button type="button" class="btn-card-manage-teams edit-series-btn" data-id="${s.seriesID}">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>
                                <span>Configure Teams</span>
                            </button>
                        ` : ''}
                    </div>
                </article>
            `;
        }).join('');

        // Attach event listeners to card buttons
        grid.querySelectorAll('.edit-series-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const id = Number(btn.dataset.id);
                openEditSeriesModal(id);
            });
        });

        grid.querySelectorAll('.del-series-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const id = Number(btn.dataset.id);
                openDeleteModal(id);
            });
        });

        grid.querySelectorAll('.btn-strip-squad-select').forEach(btn => {
            btn.addEventListener('click', () => {
                const seriesId = Number(btn.dataset.seriesId);
                const teamName = btn.dataset.team;
                openSquadSelectorModal(seriesId, teamName);
            });
        });

        grid.querySelectorAll('.btn-card-view-squads').forEach(btn => {
            btn.addEventListener('click', () => {
                const seriesId = Number(btn.dataset.seriesId);
                openSquadViewModal(seriesId);
            });
        });
    }

    // ── CREATE / EDIT SERIES MODAL ──

    function openCreateSeriesModal() {
        currentEditingId = null;
        document.getElementById('seriesModalTitle').textContent = 'Create New Series';
        document.getElementById('seriesFormTag').textContent = 'TOURNAMENT SETUP';
        document.getElementById('sf-id').value = '';
        document.getElementById('sf-name').value = '';
        document.getElementById('sf-type').value = 'Tournament';
        document.getElementById('sf-format').value = 'T20';
        document.getElementById('sf-status').value = 'Running';
        document.getElementById('sf-season').value = '2026/27';

        renderTeamsMultiSelector([]);
        openModal('seriesFormModal');
    }

    function openEditSeriesModal(seriesId) {
        const s = allSeries.find(item => item.seriesID === seriesId);
        if (!s) return;

        currentEditingId = seriesId;
        document.getElementById('seriesModalTitle').textContent = 'Edit Series & Tournament';
        document.getElementById('seriesFormTag').textContent = 'UPDATE CONFIGURATION';
        document.getElementById('sf-id').value = s.seriesID;
        document.getElementById('sf-name').value = s.seriesName || '';
        document.getElementById('sf-type').value = s.seriesType || 'Tournament';
        document.getElementById('sf-format').value = s.format || 'T20';
        document.getElementById('sf-status').value = s.status || 'Running';
        document.getElementById('sf-season').value = s.season || '2026/27';

        const selectedTeamNames = (s.teams || []).map(t => t.teamName);
        renderTeamsMultiSelector(selectedTeamNames);
        openModal('seriesFormModal');
    }

    function renderTeamsMultiSelector(preSelectedTeamNames) {
        const container = document.getElementById('sf-teams-selector');
        const counterEl = document.getElementById('teams-selected-count');
        const selectedSet = new Set((preSelectedTeamNames || []).map(n => (n || '').toLowerCase()));

        if (!allTeams.length) {
            container.innerHTML = '<p class="state">No teams found in database. Add teams first.</p>';
            counterEl.textContent = '0 teams selected';
            return;
        }

        container.innerHTML = allTeams.map(t => {
            const isChecked = selectedSet.has(t.teamName.toLowerCase());
            const crest = getTeamCrest(t.teamName, t.teamLogo);
            const flag = getCountryFlag(t.country, t.countryLogo);

            return `
                <label class="team-checkbox-card ${isChecked ? 'selected' : ''}" data-team="${esc(t.teamName)}">
                    <input type="checkbox" name="selectedTeams" value="${esc(t.teamName)}" ${isChecked ? 'checked' : ''}>
                    <img src="${esc(crest)}" alt="${esc(t.teamName)}" class="crest-mini" onerror="this.src='dummy.png'">
                    <div class="team-checkbox-meta">
                        <span class="team-checkbox-name">${esc(t.teamName)}</span>
                        <span class="team-checkbox-country">${esc(t.country)}</span>
                    </div>
                    <span class="checkbox-indicator"></span>
                </label>
            `;
        }).join('');

        const updateCount = () => {
            const checkedBoxes = container.querySelectorAll('input[type="checkbox"]:checked');
            counterEl.textContent = `${checkedBoxes.length} teams selected`;
        };

        container.querySelectorAll('input[type="checkbox"]').forEach(box => {
            box.addEventListener('change', (e) => {
                const card = e.target.closest('.team-checkbox-card');
                if (e.target.checked) card.classList.add('selected');
                else card.classList.remove('selected');
                updateCount();
            });
        });

        updateCount();
    }

    async function handleSeriesFormSubmit(e) {
        e.preventDefault();
        const submitBtn = document.getElementById('sf-submit-btn');
        submitBtn.disabled = true;

        const seriesId = document.getElementById('sf-id').value;
        const seriesName = document.getElementById('sf-name').value.trim();
        const seriesType = document.getElementById('sf-type').value;
        const format = document.getElementById('sf-format').value;
        const status = document.getElementById('sf-status').value;
        const season = document.getElementById('sf-season').value.trim() || '2026/27';

        const checkedTeams = Array.from(document.querySelectorAll('#sf-teams-selector input[name="selectedTeams"]:checked'))
            .map(cb => cb.value);

        if (!seriesName) {
            toast('Please enter a series / tournament name', 'error');
            submitBtn.disabled = false;
            return;
        }

        if (checkedTeams.length === 0) {
            toast('Please select at least one participating team', 'error');
            submitBtn.disabled = false;
            return;
        }

        const payload = {
            seriesName,
            seriesType,
            format,
            status,
            season,
            teams: checkedTeams,
            teamsCount: checkedTeams.length
        };

        try {
            const url = seriesId ? `/api/series/${seriesId}` : '/api/series';
            const method = seriesId ? 'PUT' : 'POST';

            const res = await fetch(url, {
                method,
                headers: authHeaders(),
                body: JSON.stringify(payload)
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Failed to save series');

            toast(seriesId ? 'Series updated successfully!' : 'Series created successfully!');
            closeModal('seriesFormModal');
            await loadSeries();
        } catch (err) {
            console.error('Error saving series:', err);
            toast(err.message, 'error');
        } finally {
            submitBtn.disabled = false;
        }
    }

    // ── DELETE SERIES ──

    function openDeleteModal(seriesId) {
        const s = allSeries.find(item => item.seriesID === seriesId);
        if (!s) return;
        pendingDelete = s;
        document.getElementById('del-series-name').textContent = s.seriesName;
        openModal('deleteSeriesModal');
    }

    async function handleConfirmDelete() {
        if (!pendingDelete) return;
        const btn = document.getElementById('confirm-delete-series-btn');
        btn.disabled = true;

        try {
            const res = await fetch(`/api/series/${pendingDelete.seriesID}`, {
                method: 'DELETE',
                headers: authHeaders()
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Failed to delete series');

            toast('Series deleted successfully');
            closeModal('deleteSeriesModal');
            pendingDelete = null;
            await loadSeries();
        } catch (err) {
            console.error('Error deleting series:', err);
            toast(err.message, 'error');
        } finally {
            btn.disabled = false;
        }
    }

    // ── SQUAD SELECTOR MODAL (Select from team roster) ──

    async function openSquadSelectorModal(seriesId, teamName) {
        const listEl = document.getElementById('ss-roster-list');
        listEl.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading team roster players...</p></div>';

        const s = allSeries.find(item => item.seriesID === seriesId);
        const seriesName = s ? s.seriesName : 'Tournament';

        activeSquadModalData = {
            seriesId,
            seriesName,
            teamName,
            roster: [],
            selectedIds: new Set(),
            activeRoleFilter: 'all',
            playerSearch: ''
        };

        document.getElementById('ss-series-badge').textContent = esc(seriesName.toUpperCase());
        document.getElementById('ss-team-info').textContent = `Select tournament squad for ${teamName} from their full roster.`;
        document.getElementById('ss-player-search').value = '';
        
        // Reset role tabs
        document.querySelectorAll('#ss-role-tabs .role-tab').forEach(t => {
            if (t.dataset.role === 'all') t.classList.add('active');
            else t.classList.remove('active');
        });

        // Team crest
        const crest = getTeamCrest(teamName);
        document.getElementById('ss-team-crest').src = crest;

        openModal('squadSelectModal');

        try {
            const res = await fetch(`/api/series/${seriesId}/teams/${encodeURIComponent(teamName)}/squad`, {
                headers: authHeaders()
            });
            if (!res.ok) throw new Error('Failed to load team squad');
            const data = await res.json();

            activeSquadModalData.roster = data.roster || [];
            activeSquadModalData.selectedIds = new Set(data.selectedPlayerIDs || []);

            const btnSave = document.getElementById('ss-btn-save');
            const btnDraft = document.getElementById('ss-btn-draft');
            if (data.isLocked) {
                if (btnSave) {
                    btnSave.disabled = true;
                    btnSave.innerHTML = '<span>Squad Finalized (Locked)</span>';
                }
                if (btnDraft) btnDraft.style.display = 'none';
            } else {
                if (btnSave) {
                    btnSave.disabled = false;
                    btnSave.innerHTML = '<span>Finalize & Submit Squad</span>';
                }
                if (btnDraft) {
                    btnDraft.style.display = 'inline-block';
                    btnDraft.disabled = false;
                }
            }

            updateSquadSelectorView();
        } catch (err) {
            console.error('Error loading squad:', err);
            listEl.innerHTML = '<div class="state"><p>Could not load roster players. Please try again.</p></div>';
        }
    }

    function getFilteredRoster() {
        const { roster, activeRoleFilter, playerSearch } = activeSquadModalData;
        return roster.filter(p => {
            if (activeRoleFilter !== 'all') {
                const r = (p.playerRole || '').toLowerCase();
                if (activeRoleFilter === 'batsman' && !r.includes('bat')) return false;
                if (activeRoleFilter === 'bowler' && !r.includes('bowl')) return false;
                if (activeRoleFilter === 'all-rounder' && !r.includes('all')) return false;
                if (activeRoleFilter === 'wicket-keeper' && (!r.includes('keep') && !r.includes('wk'))) return false;
            }
            if (playerSearch) {
                const name = (p.playerName || '').toLowerCase();
                const pos = (p.battingPosition || '').toLowerCase();
                if (!name.includes(playerSearch) && !pos.includes(playerSearch)) return false;
            }
            return true;
        });
    }

    function updateSquadSelectorView() {
        const total = activeSquadModalData.roster.length;
        const selected = activeSquadModalData.selectedIds.size;

        document.getElementById('ss-selected-count').textContent = selected;
        document.getElementById('ss-total-roster-count').textContent = `/ ${total} Selected`;
        document.getElementById('ss-footer-summary').textContent = `${selected} players selected for this tournament squad`;

        renderSquadRosterList();
    }

    function renderSquadRosterList() {
        const listEl = document.getElementById('ss-roster-list');
        const filtered = getFilteredRoster();
        const { selectedIds } = activeSquadModalData;

        if (!filtered.length) {
            listEl.innerHTML = '<div class="state"><p>No players match the search or filter criteria.</p></div>';
            return;
        }

        listEl.innerHTML = filtered.map(p => {
            const isChecked = selectedIds.has(p.playerID);
            const roleBadgeClass = getRoleBadgeClass(p.playerRole);
            const pic = p.playerPic || 'dummy.png';

            return `
                <div class="squad-player-row ${isChecked ? 'selected' : ''}" data-id="${p.playerID}">
                    <div class="squad-checkbox-wrap">
                        <input type="checkbox" class="squad-player-checkbox" ${isChecked ? 'checked' : ''} data-id="${p.playerID}">
                    </div>
                    <div class="squad-player-avatar-wrap">
                        <img src="${esc(pic)}" alt="${esc(p.playerName)}" class="squad-player-avatar" onerror="this.src='dummy.png'">
                    </div>
                    <div class="squad-player-details">
                        <div class="squad-player-name-row">
                            <span class="player-name">${esc(p.playerName)}</span>
                            <span class="player-role-badge ${roleBadgeClass}">${esc(p.playerRole || 'Player')}</span>
                            ${p.battingPosition ? `<span class="player-pos-badge">${esc(p.battingPositionLabel || p.battingPosition)}</span>` : ''}
                        </div>
                        <div class="squad-player-stats-row">
                            <span>Bat: ${esc(p.battingStyle || 'Right-Hand')}</span> &bull;
                            <span>Bowl: ${esc(p.bowlingStyle || 'Right-Arm')}</span> &bull;
                            <span>Runs: <strong>${p.runsScored || 0}</strong></span> &bull;
                            <span>Wickets: <strong>${p.wicketsTaken || 0}</strong></span>
                        </div>
                    </div>
                </div>
            `;
        }).join('');

        // Row click toggles selection
        listEl.querySelectorAll('.squad-player-row').forEach(row => {
            row.addEventListener('click', (e) => {
                if (e.target.tagName === 'INPUT') return; // Handled by change event
                const pid = row.dataset.id;
                const cb = row.querySelector('.squad-player-checkbox');
                cb.checked = !cb.checked;
                togglePlayerSelection(pid, cb.checked, row);
            });
        });

        listEl.querySelectorAll('.squad-player-checkbox').forEach(cb => {
            cb.addEventListener('change', (e) => {
                const pid = cb.dataset.id;
                const row = cb.closest('.squad-player-row');
                togglePlayerSelection(pid, cb.checked, row);
            });
        });
    }

    function togglePlayerSelection(playerID, isSelected, rowElement) {
        if (isSelected) {
            activeSquadModalData.selectedIds.add(playerID);
            if (rowElement) rowElement.classList.add('selected');
        } else {
            activeSquadModalData.selectedIds.delete(playerID);
            if (rowElement) rowElement.classList.remove('selected');
        }
        updateSquadSelectorView();
    }

    async function handleSaveSquad(isFinal = true) {
        const { seriesId, teamName, selectedIds } = activeSquadModalData;
        const btnSave = document.getElementById('ss-btn-save');
        const btnDraft = document.getElementById('ss-btn-draft');
        if (btnSave) btnSave.disabled = true;
        if (btnDraft) btnDraft.disabled = true;

        if (isFinal && selectedIds.size < 11) {
            toast('A minimum of 11 players is required to finalize squad', 'error');
            if (btnSave) btnSave.disabled = false;
            if (btnDraft) btnDraft.disabled = false;
            return;
        }

        try {
            const res = await fetch(`/api/series/${seriesId}/teams/${encodeURIComponent(teamName)}/squad`, {
                method: 'POST',
                headers: authHeaders(),
                body: JSON.stringify({ playerIDs: Array.from(selectedIds), isFinal: isFinal })
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.error || 'Failed to update squad selection');

            if (isFinal) {
                toast(`Finalized & submitted ${teamName} tournament squad (${selectedIds.size} players)!`);
            } else {
                toast(`Saved ${teamName} squad draft (${selectedIds.size} players)`);
            }
            closeModal('squadSelectModal');
            await loadSeries();
        } catch (err) {
            console.error('Error saving squad:', err);
            toast(err.message, 'error');
        } finally {
            if (btnSave) btnSave.disabled = false;
            if (btnDraft) btnDraft.disabled = false;
        }
    }

    // ── VIEW FULL SQUADS MODAL ──

    async function openSquadViewModal(seriesId) {
        const grid = document.getElementById('sv-cards-grid');
        const tabsContainer = document.getElementById('sv-team-tabs');

        grid.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading confirmed squads...</p></div>';
        tabsContainer.innerHTML = '';

        openModal('squadViewModal');

        try {
            const res = await fetch(`/api/series/${seriesId}`, { headers: authHeaders() });
            if (!res.ok) throw new Error('Failed to load series details');
            const series = await res.json();

            activeSquadViewData.seriesId = seriesId;
            activeSquadViewData.series = series;

            document.getElementById('squadViewTitle').textContent = `${series.seriesName} — Squads`;
            document.getElementById('sv-series-meta').textContent = `${series.format} Format • ${series.seriesType} • Season ${series.season || '2026/27'}`;
            document.getElementById('sv-series-status-tag').textContent = (series.status || 'UPCOMING').toUpperCase();

            const teams = series.teams || [];
            if (!teams.length) {
                grid.innerHTML = '<div class="state"><p>No participating teams configured for this series.</p></div>';
                return;
            }

            activeSquadViewData.activeTeamName = teams[0].teamName;

            // Render Team Tabs
            tabsContainer.innerHTML = teams.map((t, idx) => {
                const count = t.squad ? t.squad.length : (t.squadCount || 0);
                const crest = getTeamCrest(t.teamName, t.teamLogo);

                return `
                    <button type="button" class="sv-team-tab ${idx === 0 ? 'active' : ''}" data-team="${esc(t.teamName)}">
                        <img src="${esc(crest)}" alt="${esc(t.teamName)}" class="crest-tab-icon" onerror="this.src='dummy.png'">
                        <span class="tab-team-name">${esc(t.teamName)}</span>
                        <span class="tab-squad-count">${count} Players</span>
                    </button>
                `;
            }).join('');

            tabsContainer.querySelectorAll('.sv-team-tab').forEach(tab => {
                tab.addEventListener('click', () => {
                    tabsContainer.querySelectorAll('.sv-team-tab').forEach(t => t.classList.remove('active'));
                    tab.classList.add('active');
                    activeSquadViewData.activeTeamName = tab.dataset.team;
                    renderSquadViewCards();
                });
            });

            renderSquadViewCards();
        } catch (err) {
            console.error('Error opening squad view:', err);
            grid.innerHTML = '<div class="state"><p>Could not load squads. Please try again.</p></div>';
        }
    }

    function renderSquadViewCards() {
        const { series, activeTeamName } = activeSquadViewData;
        const grid = document.getElementById('sv-cards-grid');
        if (!series || !series.teams) return;

        const team = series.teams.find(t => (t.teamName || '').toLowerCase() === (activeTeamName || '').toLowerCase());
        if (!team) {
            grid.innerHTML = '<div class="state"><p>Team not found.</p></div>';
            return;
        }

        const squad = team.squad || [];
        if (!squad.length) {
            grid.innerHTML = `
                <div class="state squad-empty-msg">
                    <p>No tournament squad players selected yet for ${esc(team.teamName)}.</p>
                </div>
            `;
            return;
        }

        grid.innerHTML = squad.map(p => {
            const roleBadgeClass = getRoleBadgeClass(p.playerRole);
            const pic = p.playerPic || 'dummy.png';

            return `
                <div class="sv-player-card">
                    <div class="sv-player-card-hero">
                        <img src="${esc(pic)}" alt="${esc(p.playerName)}" class="sv-portrait" onerror="this.src='dummy.png'">
                        <span class="sv-role-badge ${roleBadgeClass}">${esc(p.playerRole || 'Player')}</span>
                    </div>
                    <div class="sv-player-card-body">
                        <h4 class="sv-player-name">${esc(p.playerName)}</h4>
                        <div class="sv-player-position-pill">${esc(p.battingPosition || 'Middle Order')}</div>
                        <div class="sv-player-specs">
                            <span>Bat: <strong>${esc(p.battingStyle || 'Right-Hand')}</strong></span>
                            <span>Bowl: <strong>${esc(p.bowlingStyle || 'Right-Arm')}</strong></span>
                        </div>
                        <div class="sv-player-stats-strip">
                            <div class="stat-col">
                                <span class="val">${p.matchesPlayed || 0}</span>
                                <span class="lbl">Matches</span>
                            </div>
                            <div class="stat-col">
                                <span class="val text-lime">${p.runsScored || 0}</span>
                                <span class="lbl">Runs</span>
                            </div>
                            <div class="stat-col">
                                <span class="val">${p.wicketsTaken || 0}</span>
                                <span class="lbl">Wickets</span>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }).join('');
    }

    function handleExportSquadCSV() {
        const { series, activeTeamName } = activeSquadViewData;
        if (!series || !series.teams) return;

        const team = series.teams.find(t => (t.teamName || '').toLowerCase() === (activeTeamName || '').toLowerCase());
        if (!team || !team.squad || !team.squad.length) {
            toast('No squad players to export for this team', 'error');
            return;
        }

        const headers = ['Player ID', 'Player Name', 'Role', 'Batting Position', 'Batting Style', 'Bowling Style', 'Matches', 'Runs', 'Wickets'];
        const rows = team.squad.map(p => [
            p.playerID,
            `"${(p.playerName || '').replace(/"/g, '""')}"`,
            `"${(p.playerRole || '').replace(/"/g, '""')}"`,
            `"${(p.battingPosition || '').replace(/"/g, '""')}"`,
            `"${(p.battingStyle || '').replace(/"/g, '""')}"`,
            `"${(p.bowlingStyle || '').replace(/"/g, '""')}"`,
            p.matchesPlayed || 0,
            p.runsScored || 0,
            p.wicketsTaken || 0
        ]);

        const csvContent = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.setAttribute('href', url);
        link.setAttribute('download', `${series.seriesName}_${team.teamName}_Squad.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        toast(`Exported ${team.teamName} squad CSV`);
    }

    window.CricketSeries = {
        openCreateModal: openCreateSeriesModal,
        openEditModal: openEditSeriesModal,
        openSquadSelector: openSquadSelectorModal,
        openSquadView: openSquadViewModal
    };

    document.addEventListener('DOMContentLoaded', init);
})();
