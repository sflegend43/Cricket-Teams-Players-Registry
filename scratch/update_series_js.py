with open('series.js', 'r', encoding='utf-8') as f:
    c = f.read().replace('\r\n', '\n')

# 1. State cleanup
t1 = """    // View & filter state matching Series and Tournaments.html
    let state = {
        tab: 'all',
        search: '',
        format: '',
        sort: 'new',
        open: {},
        menu: null,
        removed: null,
        timer: null
    };"""

r1 = """    // View & filter state
    let state = {
        search: '',
        open: {},
        menu: null,
        removed: null,
        timer: null
    };"""

assert t1 in c, "state not found!"
c = c.replace(t1, r1, 1)

# 2. Setup event listeners - remove tabs, format, sort listeners
t2 = """    function setupEventListeners() {
        // Status filter tabs
        const tabsContainer = document.getElementById('tabs');
        if (tabsContainer) {
            tabsContainer.addEventListener('click', (e) => {
                const b = e.target.closest('.tab');
                if (!b) return;
                state.tab = b.dataset.t;
                renderSeriesGrid();
            });
        }

        // Search input
        const searchInput = document.getElementById('q');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                state.search = e.target.value.trim().toLowerCase();
                renderSeriesGrid();
            });
        }

        // Format filter
        const formatSelect = document.getElementById('fmt');
        if (formatSelect) {
            formatSelect.addEventListener('change', (e) => {
                state.format = e.target.value;
                renderSeriesGrid();
            });
        }

        // Sort select
        const sortSelect = document.getElementById('sort');
        if (sortSelect) {
            sortSelect.addEventListener('change', (e) => {
                state.sort = e.target.value;
                renderSeriesGrid();
            });
        }"""

r2 = """    function setupEventListeners() {
        // Search input
        const searchInput = document.getElementById('q');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                state.search = e.target.value.trim().toLowerCase();
                renderSeriesGrid();
            });
        }"""

assert t2 in c, "setupEventListeners not found!"
c = c.replace(t2, r2, 1)

# 3. Status dot listener in form init
t3 = """        // Status change in modal
        const statusSelect = document.getElementById('sf-status');
        if (statusSelect) {
            statusSelect.addEventListener('change', updateStatusDot);
        }"""
if t3 in c:
    c = c.replace(t3, "", 1)

# 4. Remove renderTabs() function
t4 = """    function renderTabs() {
        const tabsContainer = document.getElementById('tabs');
        if (!tabsContainer) return;
        const fmt = state.format;
        const base = allSeries.filter(x => !fmt || x.format === fmt);
        const defs = [
            ["all", "All Series"],
            ["running", "Running"],
            ["upcoming", "Upcoming"],
            ["finished", "Finished"]
        ];

        tabsContainer.innerHTML = defs.map(d => {
            const count = d[0] === 'all'
                ? base.length
                : base.filter(x => (x.status || '').toLowerCase() === d[0]).length;
            const isPressed = state.tab === d[0];
            return `<button type="button" class="tab" data-t="${d[0]}" aria-pressed="${isPressed}">${d[1]}<span class="n tnum">${count}</span></button>`;
        }).join('');
    }"""

r4 = """    function renderTabs() {}"""

assert t4 in c, "renderTabs not found!"
c = c.replace(t4, r4, 1)

# 5. getFilteredSeries - remove tab, format, sort logic
t5 = """    function getFilteredSeries() {
        const t = (state.search || '').trim().toLowerCase();
        const f = state.format;
        const s = state.sort;
        const tab = state.tab;

        let list = allSeries.filter(x => {
            const statusKey = (x.status || '').toLowerCase();
            if (tab !== 'all' && statusKey !== tab) return false;
            if (f && x.format !== f) return false;
            if (t) {
                const teamNames = (x.teams || []).map(y => y.teamName || '').join(' ');
                const hay = `${x.seriesName || ''} ${x.seriesType || ''} ${x.season || ''} ${teamNames}`.toLowerCase();
                if (!hay.includes(t)) return false;
            }
            return true;
        });

        list.sort((a, b) => {
            if (s === 'az') return (a.seriesName || '').localeCompare(b.seriesName || '');
            const aSeason = parseInt(a.season) || 0;
            const bSeason = parseInt(b.season) || 0;
            const diff = (bSeason - aSeason) || ((b.seriesID || 0) - (a.seriesID || 0));
            return s === 'old' ? -diff : diff;
        });

        return list;
    }"""

r5 = """    function getFilteredSeries() {
        const t = (state.search || '').trim().toLowerCase();

        let list = allSeries.filter(x => {
            if (t) {
                const teamNames = (x.teams || []).map(y => y.teamName || '').join(' ');
                const hay = `${x.seriesName || ''} ${x.seriesType || ''} ${teamNames}`.toLowerCase();
                if (!hay.includes(t)) return false;
            }
            return true;
        });

        // Default newest first
        list.sort((a, b) => ((b.seriesID || 0) - (a.seriesID || 0)));
        return list;
    }"""

assert t5 in c, "getFilteredSeries not found!"
c = c.replace(t5, r5, 1)

# 6. card(x, userRole, managedTeam) - remove status button, menu, format, calendar
t6 = """    function card(x, userRole, managedTeam) {
        const open = !!state.open[x.seriesID];
        const LIM = 4;
        const teamsList = x.teams || [];
        const shown = open ? teamsList : teamsList.slice(0, LIM);
        const ready = teamsList.filter(t => {
            const k = getSquadStatusKey(t.squadStatus, t.squadCount);
            return k === 'submitted' || k === 'finalized';
        }).length;
        const isAdmin = userRole === 'admin';
        const statusKey = (x.status || 'upcoming').toLowerCase();

        const stBtn = isAdmin
            ? `<button type="button" class="st edit" data-s="${statusKey}" data-a="menu" data-id="${x.seriesID}" aria-haspopup="menu" aria-expanded="${state.menu === x.seriesID}"><i></i>${STL[statusKey] || statusKey}</button>`
            : `<span class="st" data-s="${statusKey}"><i></i>${STL[statusKey] || statusKey}</span>`;

        const menu = (isAdmin && state.menu === x.seriesID) ? `
            <div class="menu" role="menu">
                <small>Move series to</small>
                ${['upcoming', 'running', 'finished'].map(s => `
                    <button type="button" role="menuitemradio" aria-checked="${statusKey === s}" data-a="set" data-id="${x.seriesID}" data-v="${s}">
                        <i></i>${STL[s]}
                    </button>
                `).join('')}
            </div>
        ` : '';

        const tools = isAdmin ? `
            <div class="tools">
                <button class="ib ed" type="button" data-a="edit" data-id="${x.seriesID}" aria-label="Edit ${esc(x.seriesName)}">${ICON.edit}</button>
                <button class="ib rm" type="button" data-a="del" data-id="${x.seriesID}" aria-label="Delete ${esc(x.seriesName)}">${ICON.del}</button>
            </div>
        ` : '';

        return `
            <article class="card" data-id="${x.seriesID}">
                <div class="top">
                    <div class="stwrap">${stBtn}${menu}</div>
                    <span class="tag">${esc(x.format || 'T20')}</span>
                    <span class="tag mut">${esc(x.seriesType || 'Tournament')}</span>
                    ${tools}
                </div>
                <div class="ttl">
                    <span class="trophy">${ICON.trophy}</span>
                    <div>
                        <h3>${esc(x.seriesName)}</h3>
                        <div class="meta">
                            <span>${ICON.cal}${esc(x.season || '2026/27')}</span>
                            <span>${ICON.users}${teamsList.length} participating teams</span>
                        </div>
                    </div>
                </div>"""

r6 = """    function card(x, userRole, managedTeam) {
        const open = !!state.open[x.seriesID];
        const LIM = 4;
        const teamsList = x.teams || [];
        const shown = open ? teamsList : teamsList.slice(0, LIM);
        const ready = teamsList.filter(t => {
            const k = getSquadStatusKey(t.squadStatus, t.squadCount);
            return k === 'submitted' || k === 'finalized';
        }).length;
        const isAdmin = userRole === 'admin';

        const tools = isAdmin ? `
            <div class="tools">
                <button class="ib ed" type="button" data-a="edit" data-id="${x.seriesID}" aria-label="Edit ${esc(x.seriesName)}">${ICON.edit}</button>
                <button class="ib rm" type="button" data-a="del" data-id="${x.seriesID}" aria-label="Delete ${esc(x.seriesName)}">${ICON.del}</button>
            </div>
        ` : '';

        return `
            <article class="card" data-id="${x.seriesID}">
                <div class="top">
                    <span class="tag mut">${esc(x.seriesType || 'Tournament')}</span>
                    ${tools}
                </div>
                <div class="ttl">
                    <span class="trophy">${ICON.trophy}</span>
                    <div>
                        <h3>${esc(x.seriesName)}</h3>
                        <div class="meta">
                            <span>${ICON.users}${teamsList.length} participating teams</span>
                        </div>
                    </div>
                </div>"""

assert t6 in c, "card function not found!"
c = c.replace(t6, r6, 1)

# 7. Form modal helpers
t7 = """    function clearFormErrors() {
        const nameFld = document.getElementById('sf-name-fld');
        const seasonFld = document.getElementById('sf-season-fld');
        if (nameFld) nameFld.classList.remove('bad');
        if (seasonFld) seasonFld.classList.remove('bad');
        const counterEl = document.getElementById('teams-selected-count');
        const hintEl = document.getElementById('sf-team-hint');
        if (counterEl) counterEl.classList.remove('bad');
        if (hintEl) hintEl.classList.remove('bad');
    }

    function openCreateSeriesModal() {
        currentEditingId = null;
        document.getElementById('seriesModalTitle').innerHTML = 'Create New <span class="text-lime">Series</span>';
        document.getElementById('seriesFormTag').textContent = 'TOURNAMENT SETUP';
        document.getElementById('sf-id').value = '';
        document.getElementById('sf-name').value = '';
        document.getElementById('sf-type').value = 'Tournament';
        document.getElementById('sf-format').value = 'T20';
        document.getElementById('sf-status').value = 'Upcoming';
        document.getElementById('sf-season').value = '2026/27';
        const submitTxt = document.getElementById('sf-submit-txt');
        if (submitTxt) submitTxt.textContent = 'Save Series';

        clearFormErrors();
        updateStatusDot();
        renderTeamsMultiSelector([]);
        openModal('seriesFormModal');
        setTimeout(() => {
            const nameInput = document.getElementById('sf-name');
            if (nameInput) nameInput.focus();
        }, 120);
    }

    function openEditSeriesModal(seriesId) {
        const s = allSeries.find(item => item.seriesID === seriesId);
        if (!s) return;

        currentEditingId = seriesId;
        document.getElementById('seriesModalTitle').innerHTML = 'Edit Series &amp; <span class="text-lime">Tournament</span>';
        document.getElementById('seriesFormTag').textContent = 'UPDATE CONFIGURATION';
        document.getElementById('sf-id').value = s.seriesID;
        document.getElementById('sf-name').value = s.seriesName || '';
        document.getElementById('sf-type').value = s.seriesType || 'Tournament';
        document.getElementById('sf-format').value = s.format || 'T20';
        document.getElementById('sf-status').value = s.status ? (s.status.charAt(0).toUpperCase() + s.status.slice(1).toLowerCase()) : 'Running';
        document.getElementById('sf-season').value = s.season || '2026/27';
        const submitTxt = document.getElementById('sf-submit-txt');
        if (submitTxt) submitTxt.textContent = 'Save Changes';

        clearFormErrors();
        updateStatusDot();
        const selectedTeamNames = (s.teams || []).map(t => t.teamName);
        renderTeamsMultiSelector(selectedTeamNames);
        openModal('seriesFormModal');
        setTimeout(() => {
            const nameInput = document.getElementById('sf-name');
            if (nameInput) nameInput.focus();
        }, 120);
    }"""

r7 = """    function clearFormErrors() {
        const nameFld = document.getElementById('sf-name-fld');
        if (nameFld) nameFld.classList.remove('bad');
        const counterEl = document.getElementById('teams-selected-count');
        const hintEl = document.getElementById('sf-team-hint');
        if (counterEl) counterEl.classList.remove('bad');
        if (hintEl) hintEl.classList.remove('bad');
    }

    function openCreateSeriesModal() {
        currentEditingId = null;
        document.getElementById('seriesModalTitle').innerHTML = 'Create New <span class="text-lime">Series</span>';
        document.getElementById('seriesFormTag').textContent = 'TOURNAMENT SETUP';
        document.getElementById('sf-id').value = '';
        document.getElementById('sf-name').value = '';
        document.getElementById('sf-type').value = 'Tournament';
        const submitTxt = document.getElementById('sf-submit-txt');
        if (submitTxt) submitTxt.textContent = 'Save Series';

        clearFormErrors();
        renderTeamsMultiSelector([]);
        openModal('seriesFormModal');
        setTimeout(() => {
            const nameInput = document.getElementById('sf-name');
            if (nameInput) nameInput.focus();
        }, 120);
    }

    function openEditSeriesModal(seriesId) {
        const s = allSeries.find(item => item.seriesID === seriesId);
        if (!s) return;

        currentEditingId = seriesId;
        document.getElementById('seriesModalTitle').innerHTML = 'Edit Series &amp; <span class="text-lime">Tournament</span>';
        document.getElementById('seriesFormTag').textContent = 'UPDATE CONFIGURATION';
        document.getElementById('sf-id').value = s.seriesID;
        document.getElementById('sf-name').value = s.seriesName || '';
        document.getElementById('sf-type').value = s.seriesType || 'Tournament';
        const submitTxt = document.getElementById('sf-submit-txt');
        if (submitTxt) submitTxt.textContent = 'Save Changes';

        clearFormErrors();
        const selectedTeamNames = (s.teams || []).map(t => t.teamName);
        renderTeamsMultiSelector(selectedTeamNames);
        openModal('seriesFormModal');
        setTimeout(() => {
            const nameInput = document.getElementById('sf-name');
            if (nameInput) nameInput.focus();
        }, 120);
    }"""

assert t7 in c, "form helpers not found!"
c = c.replace(t7, r7, 1)

# 8. handleSeriesFormSubmit payload
t8 = r"""        const seriesId = document.getElementById('sf-id').value;
        const seriesName = document.getElementById('sf-name').value.trim();
        const seriesType = document.getElementById('sf-type').value;
        const format = document.getElementById('sf-format').value;
        const status = document.getElementById('sf-status').value;
        const season = document.getElementById('sf-season').value.trim() || '2026/27';

        // Validation 1: Series Name
        if (!seriesName) {
            const nameFld = document.getElementById('sf-name-fld');
            if (nameFld) nameFld.classList.add('bad');
            toast('Please enter a series / tournament name', 'error');
            const nameInput = document.getElementById('sf-name');
            if (nameInput) nameInput.focus();
            return;
        }

        // Validation 2: Season format
        if (season && !/^(19|20)\d{2}(\/\d{2})?$/.test(season)) {
            const seasonFld = document.getElementById('sf-season-fld');
            if (seasonFld) seasonFld.classList.add('bad');
            toast('Please enter a valid season (e.g. 2026 or 2026/27)', 'error');
            const seasonInput = document.getElementById('sf-season');
            if (seasonInput) seasonInput.focus();
            return;
        }

        // Validation 3: Teams count rule
        const checkedTeams = Array.from(selectedTeamsSet);
        const rule = getActiveRule();

        if (checkedTeams.length < rule.min) {
            updateTeamsCounterAndHint(true);
            toast(rule.hint || `Please select at least ${rule.min} participating teams`, 'error');
            return;
        }

        if (rule.max !== null && checkedTeams.length > rule.max) {
            updateTeamsCounterAndHint(true);
            toast(`This series type allows at most ${rule.max} teams`, 'error');
            return;
        }

        submitBtn.disabled = true;
        if (submitTxt) submitTxt.textContent = 'Saving...';

        const payload = {
            seriesName,
            seriesType,
            format,
            status,
            season,
            teams: checkedTeams,
            teamsCount: checkedTeams.length
        };"""

r8 = """        const seriesId = document.getElementById('sf-id').value;
        const seriesName = document.getElementById('sf-name').value.trim();
        const seriesType = document.getElementById('sf-type').value;

        // Validation 1: Series Name
        if (!seriesName) {
            const nameFld = document.getElementById('sf-name-fld');
            if (nameFld) nameFld.classList.add('bad');
            toast('Please enter a series / tournament name', 'error');
            const nameInput = document.getElementById('sf-name');
            if (nameInput) nameInput.focus();
            return;
        }

        // Validation 2: Teams count rule
        const checkedTeams = Array.from(selectedTeamsSet);
        const rule = getActiveRule();

        if (checkedTeams.length < rule.min) {
            updateTeamsCounterAndHint(true);
            toast(rule.hint || `Please select at least ${rule.min} participating teams`, 'error');
            return;
        }

        if (rule.max !== null && checkedTeams.length > rule.max) {
            updateTeamsCounterAndHint(true);
            toast(`This series type allows at most ${rule.max} teams`, 'error');
            return;
        }

        submitBtn.disabled = true;
        if (submitTxt) submitTxt.textContent = 'Saving...';

        const payload = {
            seriesName,
            seriesType,
            teams: checkedTeams,
            teamsCount: checkedTeams.length
        };"""

assert t8 in c, "handleSeriesFormSubmit payload not found!"
c = c.replace(t8, r8, 1)

# 9. state.removed in deleteSeries
t9 = """            state.removed = {
                seriesName: deleted.seriesName,
                seriesType: deleted.seriesType,
                format: deleted.format,
                status: deleted.status,
                season: deleted.season,
                teams: (deleted.teams || []).map(t => t.teamName),
                teamsCount: (deleted.teams || []).length
            };"""

r9 = """            state.removed = {
                seriesName: deleted.seriesName,
                seriesType: deleted.seriesType,
                teams: (deleted.teams || []).map(t => t.teamName),
                teamsCount: (deleted.teams || []).length
            };"""

assert t9 in c, "state.removed not found!"
c = c.replace(t9, r9, 1)

# 10. Squad view modal tags
t10 = """            const statusTxt = (series.status || 'UPCOMING').toUpperCase();
            const statusEl = document.getElementById('sv-status-txt');
            if (statusEl) statusEl.textContent = statusTxt;

            const nameEl = document.getElementById('sv-series-name');
            if (nameEl) nameEl.textContent = series.seriesName || 'Tournament';

            const metaContainer = document.getElementById('sv-series-meta');
            if (metaContainer) {
                metaContainer.innerHTML = `
                    <span class="tag">${esc(series.format || 'Test')} format</span>
                    <span class="tag">${esc(series.seriesType || 'Bilateral')}</span>
                    <span class="tag">Season ${esc(series.season || '2026/27')}</span>
                `;
            }"""

r10 = """            const nameEl = document.getElementById('sv-series-name');
            if (nameEl) nameEl.textContent = series.seriesName || 'Tournament';

            const metaContainer = document.getElementById('sv-series-meta');
            if (metaContainer) {
                metaContainer.innerHTML = `
                    <span class="tag">${esc(series.seriesType || 'Tournament')}</span>
                    <span class="tag">${(series.teams || []).length} Teams</span>
                `;
            }"""

assert t10 in c, "squad view modal tags not found!"
c = c.replace(t10, r10, 1)

with open('series.js', 'w', encoding='utf-8', newline='') as f:
    f.write(c.replace('\n', '\r\n'))

print('series.js updated successfully!')
