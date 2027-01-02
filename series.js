// series.js: Tournaments & Series Management



// Enables creating tournaments/series with total teams, selecting squads from team rosters,



// and tagging statuses: Running (Live), Upcoming, Finished.







(function () {



    'use strict';







    const { getUser, esc, toast } = window.CricketShell;







    let allSeries = [];



    let allTeams = [];







    // View & filter state



    let state = {



        search: '',
        focus: '',



        open: {},
removed: null,



        timer: null



    };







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



        activeTeamName: '',



        role: 'All',



        q: '',



        sort: 'order',



        view: 'cards'



    };







    const ICON = {



        trophy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4h8v6a4 4 0 0 1-8 0V4ZM8 6H4.5c0 3 1.2 4.5 3.5 4.8M16 6h3.5c0 3-1.2 4.5-3.5 4.8M12 14v3.5M8.5 20h7M10 17.5h4"/></svg>',



        cal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/></svg>',



        users: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M17 14.2c2.4 0 4 1.7 4 4.2"/></svg>',



        edit: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h4L19 9a2.1 2.1 0 0 0-3-3L5 17l-1 3Z"/></svg>',



        del: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l.8 12.5h9.4L17.5 7"/></svg>',



        eye: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>',



        pick: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5M18 8v6M15 11h6"/></svg>'



    };







    const SQL = { none: "Not started", draft: "Draft", submitted: "Submitted", finalized: "Finalized" };
const FLAG_SYMBOLS = {



        'afghanistan': 'f-afghanistan',



        'afghanistan cricket team': 'f-afghanistan',



        'australia': 'f-australia',



        'australian cricket team': 'f-australia',



        'bangladesh': 'f-bangladesh',



        'bangladesh cricket team': 'f-bangladesh',



        'england': 'f-england',



        'england cricket team': 'f-england',



        'india': 'f-india',



        'indian cricket team': 'f-india',



        'new zealand': 'f-newzealand',



        'new zealand cricket team': 'f-newzealand',



        'pakistan': 'f-pakistan',



        'pakistan cricket team': 'f-pakistan',



        'south africa': 'f-southafrica',



        'south africa cricket team': 'f-southafrica',



        'sri lanka': 'f-srilanka',



        'sri lanka cricket team': 'f-srilanka',



        'west indies': 'f-westindies',



        'west indies cricket team': 'f-westindies'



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







    function say(m, undo) {



        const t = document.getElementById('toast');



        const msg = document.getElementById('tmsg');



        const uBtn = document.getElementById('undo');



        if (!t || !msg) return;



        msg.textContent = m;



        if (uBtn) uBtn.hidden = !undo;



        t.classList.add('show');



        clearTimeout(state.timer);



        state.timer = setTimeout(() => {



            t.classList.remove('show');



        }, undo ? 5200 : 2600);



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







    function renderTeamMedal(teamName, country, logo, countryLogo) {



        const key = (teamName || '').toLowerCase().trim();



        const cKey = (country || '').toLowerCase().trim();



        const sym = FLAG_SYMBOLS[key] || FLAG_SYMBOLS[cKey];



        if (sym && !logo) {



            return `<span class="medal"><svg viewBox="0 0 60 40" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#${sym}"/></svg></span>`;



        }



        const crest = getTeamCrest(teamName, logo);



        return `<span class="medal"><img src="${esc(crest)}" alt="${esc(teamName)}" onerror="this.src='dummy.png'"></span>`;



    }







    function getSquadStatusKey(squadStatus, squadCount) {



        const s = (squadStatus || '').toLowerCase();



        if (s === 'final' || s === 'finalized') return 'finalized';



        if (s === 'submitted') return 'submitted';



        if (s === 'draft' || squadCount > 0) return 'draft';



        return 'none';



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







        // Set role-tailored subtitle



        const sub = document.getElementById('sub');



        if (sub) {



            sub.textContent = role === 'fan'



                ? 'Browse tournaments, follow the teams you pick and open their final squads.'



                : role === 'manager'



                ? 'Follow your series and submit squads for your team.'



                : 'Track tournaments, schedule statuses, and select team squads from player rosters.';



        }







        setupEventListeners();



        state.focus = focusTeamValue();

        await Promise.all([loadTeams(), loadSeries()]);

        setupFocusControl();



    }







    function setupEventListeners() {



        // Search input



        const searchInput = document.getElementById('q');



        if (searchInput) {



            searchInput.addEventListener('input', (e) => {



                state.search = e.target.value.trim().toLowerCase();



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







        // Undo button on Toast



        const undoBtn = document.getElementById('undo');



        if (undoBtn) {



            undoBtn.addEventListener('click', handleUndoDelete);



        }







        // Grid clicks delegation (menu, set status, more, edit, del, pick, view, conf)



        const grid = document.getElementById('grid');



        if (grid) {



            grid.addEventListener('click', async (e) => {



                const b = e.target.closest('[data-a]');



                if (!b) return;



                const a = b.dataset.a;



                const id = Number(b.dataset.id);



                const x = allSeries.find(s => s.seriesID === id);



                if (!x) return;







                







                







                if (a === 'more') {



                    state.open[x.seriesID] = !state.open[x.seriesID];



                    renderSeriesGrid();



                    return;



                }







                if (a === 'edit' || a === 'conf') {



                    openEditSeriesModal(x.seriesID);



                    return;



                }







                if (a === 'del') {



                    openDeleteModal(x.seriesID);



                    return;



                }







                if (a === 'view') {



                    openSquadViewModal(x.seriesID);



                    return;



                }







                if (a === 'pick') {



                    const teamName = b.dataset.t;



                    openSquadSelectorModal(x.seriesID, teamName);



                    return;



                }



            });



        }







        // Close dropdown when clicking outside or pressing Escape



        // Series Form Submit



        const seriesForm = document.getElementById('series-form');



        if (seriesForm) {



            seriesForm.addEventListener('submit', handleSeriesFormSubmit);



        }







        // Series Type change



        const typeSelect = document.getElementById('sf-type');



        if (typeSelect) {



            typeSelect.addEventListener('change', () => {



                const rule = getActiveRule();



                if (rule.max !== null && selectedTeamsSet.size > rule.max) {



                    const arr = Array.from(selectedTeamsSet).slice(0, rule.max);



                    selectedTeamsSet = new Set(arr);



                    toast(`Selection adjusted to ${rule.max} teams for ${typeSelect.value}`);



                }



                renderFilteredTeams();



            });



        }















        // Teams search input inside modal



        const teamSearch = document.getElementById('sf-team-search');



        if (teamSearch) {



            teamSearch.addEventListener('input', (e) => {



                teamFilterQuery = e.target.value.trim().toLowerCase();



                renderFilteredTeams();



            });



        }







        // Select All Teams



        const selectAllBtn = document.getElementById('sf-select-all-btn');



        if (selectAllBtn) {



            selectAllBtn.addEventListener('click', () => {



                const rule = getActiveRule();



                const visibleTeams = getVisibleTeams();



                let limit = visibleTeams.length;



                if (rule.max !== null) limit = Math.min(rule.max, limit);



                selectedTeamsSet.clear();



                for (let i = 0; i < limit; i++) {



                    selectedTeamsSet.add(visibleTeams[i].teamName);



                }



                renderFilteredTeams();



            });



        }







        // Clear All Teams



        const clearAllBtn = document.getElementById('sf-clear-all-btn');



        if (clearAllBtn) {



            clearAllBtn.addEventListener('click', () => {



                selectedTeamsSet.clear();



                renderFilteredTeams();



            });



        }







        // Modal Close handlers (buttons with data-close)



        document.querySelectorAll('[data-close]').forEach(btn => {



            btn.addEventListener('click', () => {



                const targetModal = btn.dataset.close;



                closeModal(targetModal);



            });



        });







        // Close on overlay backdrop click



        document.querySelectorAll('.modal-overlay').forEach(modal => {



            modal.addEventListener('click', (e) => {



                if (e.target === modal) {



                    closeModal(modal.id);



                }



            });



        });







        // Close modal on Escape key



        document.addEventListener('keydown', (e) => {



            if (e.key === 'Escape') {



                const activeModal = document.querySelector('.modal-overlay.active, .modal-overlay.open');



                if (activeModal) {



                    closeModal(activeModal.id);



                }



            }



        });







        // Delete Series Confirmation



        const confirmDeleteBtn = document.getElementById('confirm-delete-series-btn');



        if (confirmDeleteBtn) {



            confirmDeleteBtn.addEventListener('click', handleConfirmDelete);



        }







        // Squad Selector Quick Actions



        const btnTop15 = document.getElementById('ss-btn-top15');



        if (btnTop15) {



            btnTop15.addEventListener('click', () => {



                const roster = activeSquadModalData.roster;



                activeSquadModalData.selectedIds.clear();



                // Target balanced composition: 1 keeper, 5 batters, 3 all-rounders, 6 bowlers



                const quotas = [



                    { pattern: r => r.includes('keep') || r.includes('wk'), max: 1 },



                    { pattern: r => r.includes('bat') && !r.includes('bowl') && !r.includes('keep') && !r.includes('wk'), max: 5 },



                    { pattern: r => r.includes('all'), max: 3 },



                    { pattern: r => r.includes('bowl') && !r.includes('all'), max: 6 }



                ];



                quotas.forEach(q => {



                    const matched = roster.filter(p => q.pattern((p.playerRole || '').toLowerCase()));



                    matched.slice(0, q.max).forEach(p => {



                        if (activeSquadModalData.selectedIds.size < 15) {



                            activeSquadModalData.selectedIds.add(p.playerID);



                        }



                    });



                });



                // If any quota under-filled, add from remaining roster up to 15



                if (activeSquadModalData.selectedIds.size < 15) {



                    for (const p of roster) {



                        if (activeSquadModalData.selectedIds.size >= 15) break;



                        activeSquadModalData.selectedIds.add(p.playerID);



                    }



                }



                updateSquadSelectorView();



                toast('Balanced 15 players selected.');



            });



        }







        const btnSelectAll = document.getElementById('ss-btn-all');



        if (btnSelectAll) {



            btnSelectAll.addEventListener('click', () => {



                const roster = activeSquadModalData.roster;



                activeSquadModalData.selectedIds.clear();



                const limit = Math.min(25, roster.length);



                for (let i = 0; i < limit; i++) {



                    activeSquadModalData.selectedIds.add(roster[i].playerID);



                }



                updateSquadSelectorView();



                if (roster.length > 25) {



                    toast('Selected first 25 players (squad maximum limit).');



                } else {



                    toast(`Selected all ${limit} players.`);



                }



            });



        }







        const btnClear = document.getElementById('ss-btn-clear');



        if (btnClear) {



            btnClear.addEventListener('click', () => {



                activeSquadModalData.selectedIds.clear();



                updateSquadSelectorView();



                toast('Squad selection cleared.');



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



                roleTabs.forEach(t => {



                    t.classList.remove('active');



                    t.setAttribute('aria-pressed', 'false');



                });



                tab.classList.add('active');



                tab.setAttribute('aria-pressed', 'true');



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



        const btnReopenSquad = document.getElementById('ss-btn-reopen');



        if (btnReopenSquad) {



            btnReopenSquad.addEventListener('click', () => {



                const formView = document.getElementById('ss-form-view');



                const doneView = document.getElementById('ss-done-view');



                if (formView && doneView) {



                    doneView.hidden = true;



                    formView.hidden = false;



                }



            });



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



        const grid = document.getElementById('grid');



        if (grid) {



            grid.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading tournaments &amp; series...</p></div>';



        }



        try {



            const res = await fetch('/api/series', { headers: authHeaders() });



            if (res.status === 401) {
                window.CricketShell.handleUnauthorized();
                return;
            }
            if (!res.ok) throw new Error('Failed to fetch series');



            allSeries = await res.json();



            renderSeriesGrid();



        } catch (err) {



            console.error('Error loading series:', err);



            if (grid) {



                grid.innerHTML = '<div class="empty"><b>Could not load series</b>Please verify the backend server is running and try again.</div>';



            }



        }



    }







    function renderTabs() {}







    // ── Focus team: manager's own team, fan's saved preference ──

    function focusTeamValue() {
        const user = getUser() || {};
        const role = (user.role || '').toLowerCase();
        if (role === 'manager') return user.teamName || '';
        if (role === 'fan') return user.preferredTeam || '';
        return state.focus || '';
    }

    function showFocusHint(text) {
        const hint = document.getElementById('focus-hint');
        if (!hint) return;
        hint.textContent = text || '';
        hint.hidden = !text;
    }

    function applyFocus(team) {
        state.focus = team || '';
        const key = state.focus.trim().toLowerCase();
        allSeries.forEach(s => {
            s.isFavorite = Boolean(key) && (s.teams || []).some(
                t => (t.teamName || '').trim().toLowerCase() === key
            );
        });
    }

    function setupFocusControl() {
        const sel = document.getElementById('focus-team');
        if (!sel) return;

        const user = getUser() || {};
        const role = (user.role || '').toLowerCase();
        const current = state.focus;

        const options = ['<option value="">Newest series first</option>'];
        allTeams.forEach(t => {
            options.push(`<option value="${esc(t.teamName)}">${esc(t.teamName)}</option>`);
        });
        sel.innerHTML = options.join('');
        if (current && !allTeams.some(t => t.teamName === current)) {
            sel.insertAdjacentHTML('beforeend', `<option value="${esc(current)}">${esc(current)}</option>`);
        }
        sel.value = current;

        if (role === 'manager') {
            sel.disabled = true;
            const lbl = document.getElementById('focus-label');
            if (lbl) lbl.textContent = 'Your team';
            showFocusHint('');
            return;
        }

        if (role === 'admin') {
            sel.disabled = true;
            showFocusHint('Newest series show first.');
            return;
        }

        showFocusHint(current ? '' : 'Pick a team to keep its series at the top.');

        sel.addEventListener('change', async () => {
            const team = sel.value;
            sel.disabled = true;
            try {
                const res = await fetch('/api/me', {
                    method: 'PUT',
                    headers: authHeaders(),
                    body: JSON.stringify({
                        fullname: (user.fullname || 'Fan').trim() || 'Fan',
                        preferredTeam: team
                    })
                });
                const data = await res.json().catch(() => ({}));
                if (!res.ok) throw new Error(data.error || 'Could not save your preference');

                const stored = { ...(getUser() || {}), preferredTeam: data.user ? data.user.preferredTeam : (team || null) };
                localStorage.setItem('cricketUser', JSON.stringify(stored));

                applyFocus(team);
                renderSeriesGrid();
                showFocusHint(team ? '' : 'Newest series show first.');
                toast(team ? `${team} series are pinned to the top.` : 'Team preference cleared.');
            } catch (err) {
                toast(err.message || 'Could not save your preference', 'error');
                sel.value = state.focus;
            } finally {
                sel.disabled = false;
            }
        });
    }

    function getFilteredSeries() {



        const t = (state.search || '').trim().toLowerCase();







        let list = allSeries.filter(x => {



            if (t) {



                const teamNames = (x.teams || []).map(y => y.teamName || '').join(' ');



                const hay = `${x.seriesName || ''} ${x.seriesType || ''} ${teamNames}`.toLowerCase();



                if (!hay.includes(t)) return false;



            }



            return true;



        });







        // Own-team series first, then newest first

        applyFocus(state.focus)



        list.sort((a, b) =>
            (Number(b.isFavorite) - Number(a.isFavorite)) ||
            ((b.seriesID || 0) - (a.seriesID || 0)));



        return list;



    }







    function teamRow(x, t, userRole, managedTeam) {



        const sqKey = getSquadStatusKey(t.squadStatus, t.squadCount);



        const isMine = userRole === 'manager' && (managedTeam || '').toLowerCase() === (t.teamName || '').toLowerCase();



        // Section 8.1 rule: render button ONLY when server flag canSelectSquad is true



        const canPick = Boolean(t.canSelectSquad);



        const pickLabel = (sqKey === 'none') ? 'Select squad' : 'Edit squad';







        const btn = canPick ? `



            <button type="button" class="act" data-a="pick" data-id="${x.seriesID}" data-t="${esc(t.teamName)}" title="${pickLabel} for ${esc(t.teamName)}">



                ${ICON.pick}${pickLabel}



            </button>



        ` : '';







        return `



            <div class="tr${isMine ? ' mine' : ''}">



                ${renderTeamMedal(t.teamName, t.country, t.teamLogo, t.countryLogo)}



                <b>${esc(t.teamName)}${isMine ? ' <span style="color:var(--lime);font-weight:500;font-size:12.5px">· your team</span>' : ''}</b>



                <span class="sq" data-s="${sqKey}"><i></i>${SQL[sqKey]}</span>



                ${btn}



            </div>



        `;



    }







    function card(x, userRole, managedTeam) {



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



            <article class="card${x.isFavorite ? ' card-fav' : ''}" data-id="${x.seriesID}">



                <div class="top">



                    <span class="tag mut">${esc(x.seriesType || 'Tournament')}</span>



                    ${tools}



                </div>



                <div class="ttl">



                    <span class="trophy">${ICON.trophy}</span>



                    <div>



                        <h3>${esc(x.seriesName)}</h3>



                        <div class="meta">



                            <span>${ICON.users}${teamsList.length} ${teamsList.length === 1 ? 'team' : 'teams'} competing</span>



                        </div>



                    </div>



                </div>



                <div class="prog">



                    <div class="lab">



                        <span>Squads ready</span>



                        <b class="tnum">${ready} of ${teamsList.length}</b>



                    </div>



                    <div class="segs">



                        ${teamsList.map(t => {



                            const k = getSquadStatusKey(t.squadStatus, t.squadCount);



                            return `<i data-s="${k}" title="${esc(t.teamName)}: ${SQL[k]}"></i>`;



                        }).join('')}



                    </div>



                </div>



                <div class="teams">



                    ${shown.map(t => teamRow(x, t, userRole, managedTeam)).join('')}



                    ${teamsList.length > LIM ? `



                        <button type="button" class="more" data-a="more" data-id="${x.seriesID}">



                            ${open ? 'Show fewer teams' : `Show ${teamsList.length - LIM} more team${(teamsList.length - LIM) > 1 ? 's' : ''}`}



                        </button>



                    ` : ''}



                </div>



                <div class="foot${isAdmin ? '' : ' one'}">



                    <button type="button" class="fb pri" data-a="view" data-id="${x.seriesID}">



                        ${ICON.eye}View full squads



                    </button>



                    ${isAdmin ? `



                        <button type="button" class="fb sec" data-a="conf" data-id="${x.seriesID}">



                            ${ICON.users}Configure teams



                        </button>



                    ` : ''}



                </div>



            </article>



        `;



    }







    function renderSeriesGrid() {



        const grid = document.getElementById('grid');



        if (!grid) return;



        renderTabs();







        const user = getUser();



        const role = (user && user.role ? user.role.toLowerCase() : 'fan');



        const managedTeam = (user && (user.managedTeam || user.teamName)) || '';



        const isAdmin = role === 'admin';







        const list = getFilteredSeries();







        if (!list.length) {



            grid.innerHTML = `



                <div class="empty">



                    <b>No series found</b>



                    ${allSeries.length ? 'Try another search, or clear the team filter.' : (isAdmin ? 'Create the first series to get started.' : 'No series have been created yet.')}



                </div>



            `;



        } else {



            const favList = list.filter(x => x.isFavorite);
            const restList = list.filter(x => !x.isFavorite);
            const groupHead = (title, count) => `
                <div class="group-hd">
                    <h2>${esc(title)}</h2>
                    <span class="group-count tnum">${count}</span>
                </div>
            `;

            if (favList.length && restList.length) {
                grid.innerHTML =
                    groupHead(state.focus, favList.length) +
                    favList.map(x => card(x, role, managedTeam)).join('') +
                    groupHead('Other series', restList.length) +
                    restList.map(x => card(x, role, managedTeam)).join('');
            } else {
                grid.innerHTML = list.map(x => card(x, role, managedTeam)).join('');
            }



        }







        const createBtn = document.getElementById('create-series-btn');



        if (createBtn) createBtn.hidden = !isAdmin;



    }







    
// ── CREATE / EDIT SERIES MODAL ──







    const SERIES_RULES = {



        'Bilateral': { min: 2, max: 2, hint: 'A bilateral series needs exactly 2 participating teams.' },



        'Tri-Series': { min: 3, max: 3, hint: 'A tri-series needs exactly 3 participating teams.' },



        'Quad-Series': { min: 4, max: 4, hint: 'A quad-series needs exactly 4 participating teams.' },



        'Tournament': { min: 3, max: null, hint: 'Select at least 3 teams for a multi-team tournament.' },



        'Knockout': { min: 4, max: null, hint: 'Select at least 4 teams for a knockout tournament.' },



        'League': { min: 4, max: null, hint: 'Select at least 4 teams for a franchise league.' },



        'ICC Event': { min: 4, max: null, hint: 'Select at least 4 teams for an ICC Championship event.' }



    };







    let selectedTeamsSet = new Set();



    let teamFilterQuery = '';







    function getActiveRule() {



        const typeSelect = document.getElementById('sf-type');



        const val = typeSelect ? typeSelect.value : 'Tournament';



        return SERIES_RULES[val] || { min: 1, max: null, hint: 'Select participating teams for this tournament.' };



    }







    function updateTeamsCounterAndHint(isSubmitted) {



        const counterEl = document.getElementById('teams-selected-count');



        const hintEl = document.getElementById('sf-team-hint');



        const rule = getActiveRule();



        const count = selectedTeamsSet.size;







        if (counterEl) {



            counterEl.textContent = `${count} of ${allTeams.length} selected`;



            const isBad = isSubmitted && (count < rule.min || (rule.max !== null && count > rule.max));



            counterEl.classList.toggle('bad', isBad);



        }







        if (hintEl) {



            hintEl.textContent = rule.hint;



            const isBad = isSubmitted && (count < rule.min || (rule.max !== null && count > rule.max));



            hintEl.classList.toggle('bad', isBad);



        }



    }







    
function clearFormErrors() {



        const nameFld = document.getElementById('sf-name-fld');



        if (nameFld) nameFld.classList.remove('bad');



        const counterEl = document.getElementById('teams-selected-count');



        const hintEl = document.getElementById('sf-team-hint');



        if (counterEl) counterEl.classList.remove('bad');



        if (hintEl) hintEl.classList.remove('bad');



    }







    function openCreateSeriesModal() {



        currentEditingId = null;



        document.getElementById('seriesModalTitle').textContent = 'Create series';



        document.getElementById('seriesFormTag').textContent = 'Series setup';



        document.getElementById('sf-id').value = '';



        document.getElementById('sf-name').value = '';



        document.getElementById('sf-type').value = 'Tournament';



        const submitTxt = document.getElementById('sf-submit-txt');



        if (submitTxt) submitTxt.textContent = 'Save series';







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



        document.getElementById('seriesModalTitle').textContent = 'Edit series';



        document.getElementById('seriesFormTag').textContent = 'Series setup';



        document.getElementById('sf-id').value = s.seriesID;



        document.getElementById('sf-name').value = s.seriesName || '';



        document.getElementById('sf-type').value = s.seriesType || 'Tournament';



        const submitTxt = document.getElementById('sf-submit-txt');



        if (submitTxt) submitTxt.textContent = 'Save changes';







        clearFormErrors();



        const selectedTeamNames = (s.teams || []).map(t => t.teamName);



        renderTeamsMultiSelector(selectedTeamNames);



        openModal('seriesFormModal');



        setTimeout(() => {



            const nameInput = document.getElementById('sf-name');



            if (nameInput) nameInput.focus();



        }, 120);



    }







    function renderFilteredTeams() {



        const container = document.getElementById('sf-teams-selector');



        if (!container) return;







        if (!allTeams.length) {



            container.innerHTML = '<div class="series-teams-none">No teams found in database. Add teams first.</div>';



            updateTeamsCounterAndHint(false);



            return;



        }







        const q = (teamFilterQuery || '').toLowerCase();



        const filtered = allTeams.filter(t => {



            if (!q) return true;



            const haystack = `${t.teamName || ''} ${t.country || ''}`.toLowerCase();



            return haystack.includes(q);



        });







        if (!filtered.length) {



            container.innerHTML = '<div class="series-teams-none">No teams match your search query.</div>';



            updateTeamsCounterAndHint(false);



            return;



        }







        container.innerHTML = filtered.map(t => {



            const isChecked = selectedTeamsSet.has(t.teamName);



            const crest = getTeamCrest(t.teamName, t.teamLogo);



            const flag = getCountryFlag(t.country, t.countryLogo);







            return `



                <div class="team-row-card ${isChecked ? 'selected' : ''}" role="checkbox" aria-checked="${isChecked}" tabindex="0" data-team="${esc(t.teamName)}">



                    <span class="team-crest-medal">



                        <img src="${esc(crest)}" alt="${esc(t.teamName)}" onerror="this.onerror=null;this.src='dummy.png';">



                    </span>



                    <div class="team-row-meta">



                        <b>${esc(t.teamName)}</b>



                        <span>



                            <img src="${esc(flag)}" alt="${esc(t.country)}" class="team-flag-mini" onerror="this.style.display='none';">



                            ${esc(t.country)}



                        </span>



                    </div>



                    <span class="team-cb-indicator" aria-hidden="true">



                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">



                            <path d="m5 12 5 5 9-10"/>



                        </svg>



                    </span>



                </div>



            `;



        }).join('');







        container.querySelectorAll('.team-row-card').forEach(card => {



            const toggleTeam = () => {



                const teamName = card.dataset.team;



                const rule = getActiveRule();



                const currentlySelected = selectedTeamsSet.has(teamName);







                if (!currentlySelected && rule.max !== null && selectedTeamsSet.size >= rule.max) {



                    toast(`This series type allows only ${rule.max} teams. Deselect one first.`, 'error');



                    return;



                }







                if (currentlySelected) {



                    selectedTeamsSet.delete(teamName);



                    card.classList.remove('selected');



                    card.setAttribute('aria-checked', 'false');



                } else {



                    selectedTeamsSet.add(teamName);



                    card.classList.add('selected');



                    card.setAttribute('aria-checked', 'true');



                }



                updateTeamsCounterAndHint(false);



            };







            card.addEventListener('click', toggleTeam);



            card.addEventListener('keydown', (e) => {



                if (e.key === ' ' || e.key === 'Enter') {



                    e.preventDefault();



                    toggleTeam();



                }



            });



        });







        updateTeamsCounterAndHint(false);



    }







    function renderTeamsMultiSelector(preSelectedTeamNames) {



        selectedTeamsSet = new Set((preSelectedTeamNames || []).map(n => (n || '').trim()));



        teamFilterQuery = '';







        const searchInput = document.getElementById('sf-team-search');



        if (searchInput) searchInput.value = '';







        renderFilteredTeams();



    }







    async function handleSeriesFormSubmit(e) {



        e.preventDefault();



        const submitBtn = document.getElementById('sf-submit-btn');



        const submitTxt = document.getElementById('sf-submit-txt');







        const seriesId = document.getElementById('sf-id').value;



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



            if (submitTxt) submitTxt.textContent = seriesId ? 'Save Changes' : 'Save Series';



        }



    }







    // ── DELETE SERIES ──







    function openDeleteModal(seriesId) {



        const s = allSeries.find(item => item.seriesID === seriesId);



        if (!s) return;



        pendingDelete = s;



        const textEl = document.getElementById('del-series-text');



        if (textEl) {



            textEl.textContent = 'Delete "' + s.seriesName + '"? This cannot be undone.';



        }



        openModal('deleteSeriesModal');



    }







    async function handleConfirmDelete() {



        if (!pendingDelete) return;



        const btn = document.getElementById('confirm-delete-series-btn');



        if (btn) btn.disabled = true;







        const deleted = pendingDelete;



        try {



            const res = await fetch(`/api/series/${deleted.seriesID}`, {



                method: 'DELETE',



                headers: authHeaders()



            });



            const data = await res.json();



            if (!res.ok) throw new Error(data.error || 'Failed to delete series');







            closeModal('deleteSeriesModal');



            pendingDelete = null;







            state.removed = {



                seriesName: deleted.seriesName,



                seriesType: deleted.seriesType,



                teams: (deleted.teams || []).map(t => t.teamName),



                teamsCount: (deleted.teams || []).length



            };







            await loadSeries();



            say(`${deleted.seriesName} deleted.`, true);



        } catch (err) {



            console.error('Error deleting series:', err);



            toast(err.message, 'error');



        } finally {



            if (btn) btn.disabled = false;



        }



    }







    async function handleUndoDelete() {



        if (!state.removed) return;



        const toRestore = state.removed;



        state.removed = null;



        const undoBtn = document.getElementById('undo');



        if (undoBtn) undoBtn.hidden = true;







        try {



            const res = await fetch('/api/series', {



                method: 'POST',



                headers: authHeaders(),



                body: JSON.stringify(toRestore)



            });



            const data = await res.json();



            if (!res.ok) throw new Error(data.error || 'Failed to restore series');



            await loadSeries();



            say(`${toRestore.seriesName} restored.`);



        } catch (err) {



            console.error('Error restoring series:', err);



            toast(err.message, 'error');



        }



    }







    // ── SQUAD SELECTOR MODAL (Select from team roster) ──







    async function openSquadSelectorModal(seriesId, teamName) {



        const currentUser = getUser();



        // Section 8.1 rule: bails out if not manager



        if (!currentUser || currentUser.role !== 'manager') return;







        const listEl = document.getElementById('ss-roster-list');



        listEl.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading your team roster...</p></div>';







        const s = allSeries.find(item => item.seriesID === seriesId);



        const seriesName = s ? s.seriesName : 'Tournament';



        const resolvedTeam = currentUser.teamName || teamName;







        activeSquadModalData = {



            seriesId,



            seriesName,



            teamName: resolvedTeam,



            roster: [],



            selectedIds: new Set(),



            activeRoleFilter: 'all',



            playerSearch: ''



        };







        const formView = document.getElementById('ss-form-view');



        const doneView = document.getElementById('ss-done-view');



        if (formView) formView.hidden = false;



        if (doneView) doneView.hidden = true;







        document.getElementById('ss-series-badge').textContent = esc(seriesName.toUpperCase());



        document.getElementById('ss-team-info').innerHTML = `Choose the squad for <strong id="ss-team-strong">${esc(resolvedTeam)}</strong> from their full roster.`;



        const ssPlayerSearch = document.getElementById('ss-player-search');



        if (ssPlayerSearch) ssPlayerSearch.value = '';



        



        // Reset role tabs



        document.querySelectorAll('#ss-role-tabs .role-tab').forEach(t => {



            const isActive = t.dataset.role === 'all';



            t.classList.toggle('active', isActive);



            t.setAttribute('aria-pressed', String(isActive));



        });







        // Team crest / flag



        const crestWrap = document.getElementById('ss-crest-wrap');



        if (crestWrap) {



            const key = (resolvedTeam || '').toLowerCase().trim();



            const sym = FLAG_SYMBOLS[key];



            if (sym) {



                crestWrap.innerHTML = `<svg viewBox="0 0 60 40" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="width:100%;height:100%;"><use href="#${sym}"/></svg>`;



            } else {



                const crest = getTeamCrest(resolvedTeam);



                crestWrap.innerHTML = `<img id="ss-team-crest" src="${esc(crest)}" alt="${esc(resolvedTeam)}" class="squad-header-crest" onerror="this.src='dummy.png'">`;



            }



        }







        openModal('squadSelectModal');







        try {



            const res = await fetch(`/api/series/${seriesId}/squad/own`, {



                headers: authHeaders()



            });



            if (!res.ok) {



                const errData = await res.json().catch(() => ({}));



                throw new Error(errData.error || 'Failed to load team squad');



            }



            const data = await res.json();







            activeSquadModalData.teamName = data.teamName || resolvedTeam;



            activeSquadModalData.roster = data.roster || [];



            activeSquadModalData.selectedIds = new Set(data.selectedIDs || []);







            const btnSave = document.getElementById('ss-btn-save');



            const btnDraft = document.getElementById('ss-btn-draft');



            if (data.isLocked) {



                if (btnSave) {



                    btnSave.disabled = true;



                    btnSave.setAttribute('aria-disabled', 'true');



                    btnSave.innerHTML = '<span>Squad Finalized (Locked)</span>';



                }



                if (btnDraft) btnDraft.style.display = 'none';



            } else {



                if (btnSave) {



                    btnSave.disabled = false;



                    btnSave.setAttribute('aria-disabled', 'false');



                    btnSave.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"/></svg><span>Finalize &amp; Submit Squad</span>`;



                }



                if (btnDraft) {



                    btnDraft.style.display = 'inline-flex';



                    btnDraft.disabled = false;



                }



            }







            updateSquadSelectorView();



        } catch (err) {



            console.error('Error loading squad:', err);



            listEl.innerHTML = `<div class="state"><p>${esc(err.message || 'Could not load roster players. Please try again.')}</p></div>`;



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



        const { roster, selectedIds } = activeSquadModalData;



        const total = roster.length;



        const selected = selectedIds.size;







        // Role counting in selected squad



        let cntWk = 0, cntBat = 0, cntAr = 0, cntBowl = 0;



        selectedIds.forEach(id => {



            const p = roster.find(item => item.playerID === id);



            if (!p) return;



            const r = (p.playerRole || '').toLowerCase();



            if (r.includes('keep') || r.includes('wk')) cntWk++;



            else if (r.includes('all')) cntAr++;



            else if (r.includes('bowl')) cntBowl++;



            else if (r.includes('bat')) cntBat++;



        });







        // Role counting across entire candidate roster



        let totWk = 0, totBat = 0, totAr = 0, totBowl = 0;



        roster.forEach(p => {



            const r = (p.playerRole || '').toLowerCase();



            if (r.includes('keep') || r.includes('wk')) totWk++;



            else if (r.includes('all')) totAr++;



            else if (r.includes('bowl')) totBowl++;



            else if (r.includes('bat')) totBat++;



        });







        // Counter numbers



        const selCountEl = document.getElementById('ss-selected-count');



        if (selCountEl) selCountEl.textContent = selected;



        const selCount2El = document.getElementById('ss-selected-count-2');



        if (selCount2El) selCount2El.textContent = selected;



        const maxCountEl = document.getElementById('ss-max-count');



        if (maxCountEl) maxCountEl.textContent = '25';







        const minNoteEl = document.getElementById('ss-min-note');



        if (minNoteEl) minNoteEl.textContent = selected >= 11 ? '' : 'min 11';







        // Progress bar



        const trackEl = document.getElementById('ss-progress-track');



        if (trackEl) {



            trackEl.classList.toggle('ok', selected >= 11);



            trackEl.setAttribute('aria-valuenow', Math.min(selected, 11));



        }







        const fillEl = document.getElementById('ss-progress-fill');



        if (fillEl) {



            const fillPct = Math.min(100, (selected / 11) * 100);



            fillEl.style.width = `${fillPct}%`;



        }







        const statusEl = document.getElementById('ss-progress-status');



        if (statusEl) {



            if (selected >= 11) {

                statusEl.textContent = 'Minimum squad size reached.';

            } else {

                statusEl.textContent = 'Pick at least 11 players to submit.';

            }



        }







        const stepEl = document.getElementById('ss-progress-step');



        if (stepEl) {



            stepEl.textContent = selected >= 11 ? '' : `${selected} of 11`;



        }







        // Role mix strip
        const mixStrip = document.getElementById('ss-role-mix-strip');
        if (mixStrip) {
            const wkWarn = cntWk < 1;
            mixStrip.innerHTML = `
                <span class="squad-mix-pill ${wkWarn ? 'warn' : ''}"><b class="tnum">${cntWk}</b> Keepers</span>
                <span class="squad-mix-pill"><b class="tnum">${cntBat}</b> Batters</span>
                <span class="squad-mix-pill"><b class="tnum">${cntAr}</b> All-rounders</span>
                <span class="squad-mix-pill"><b class="tnum">${cntBowl}</b> Bowlers</span>
            `;
        }







        // Role filter tab count badges



        const cntAll = document.getElementById('ss-cnt-all');



        if (cntAll) cntAll.textContent = total;



        const cntBatTab = document.getElementById('ss-cnt-bat');



        if (cntBatTab) cntBatTab.textContent = totBat;



        const cntBowlTab = document.getElementById('ss-cnt-bowl');



        if (cntBowlTab) cntBowlTab.textContent = totBowl;



        const cntArTab = document.getElementById('ss-cnt-ar');



        if (cntArTab) cntArTab.textContent = totAr;



        const cntWkTab = document.getElementById('ss-cnt-wk');



        if (cntWkTab) cntWkTab.textContent = totWk;







        // Validation & Footer



        const isValid = (selected >= 11 && cntWk >= 1 && selected <= 25);



        const footerSummary = document.getElementById('ss-footer-summary');



        if (footerSummary) {



            if (isValid) {



                footerSummary.className = 'footer-feedback msg good';



                footerSummary.textContent = `${selected} players selected. Ready to submit.`;



            } else if (selected < 11) {



                footerSummary.className = 'footer-feedback msg bad';



                const rem = 11 - selected;



                footerSummary.textContent = `Pick ${rem} more player${rem > 1 ? 's' : ''} (minimum 11).`;



            } else if (cntWk < 1) {



                footerSummary.className = 'footer-feedback msg bad';



                footerSummary.textContent = 'Include at least one wicket-keeper.';



            } else {



                footerSummary.className = 'footer-feedback msg';



                footerSummary.textContent = `${selected} players selected for this tournament squad.`;



            }



        }







        const btnSave = document.getElementById('ss-btn-save');



        if (btnSave && !btnSave.textContent.includes('Locked')) {



            btnSave.disabled = !isValid;



            btnSave.setAttribute('aria-disabled', String(!isValid));



        }







        renderSquadRosterList();



    }







    function renderSquadRosterList() {



        const listEl = document.getElementById('ss-roster-list');



        const filtered = getFilteredRoster();



        const { selectedIds } = activeSquadModalData;







        if (!filtered.length) {



            listEl.innerHTML = '<div class="squad-none">No players match your search or filter.</div>';



            return;



        }







        const tickSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"/></svg>';







        listEl.innerHTML = filtered.map(p => {



            const isChecked = selectedIds.has(p.playerID);



            const canonRole = normalizeRole(p.playerRole);



            const roleLabels = {



                Batsman: 'Batsman',



                Bowler: 'Bowler',



                AllRounder: 'All-Rounder',



                WicketKeeper: 'Wicket-Keeper'



            };



            const roleLabel = roleLabels[canonRole] || p.playerRole || 'Player';



            const rawPos = p.battingPositionLabel || p.battingPosition || '';



            const formattedPos = rawPos ? rawPos.replace(/_/g, ' ').toLowerCase().replace(/\b\w/g, c => c.toUpperCase()) : '';



            const pic = p.playerPic || `Players Pics/${p.playerName}.png`;



            const initials = (p.playerName || 'CR').trim().split(/\s+/).map(w => w[0]).slice(0, 2).join('').toUpperCase();







            return `



                <button type="button" class="squad-player-card squad-player-row ${isChecked ? 'selected' : ''}" role="checkbox" aria-checked="${isChecked}" data-id="${p.playerID}">



                    <span class="squad-cb">${tickSvg}</span>



                    <span class="squad-av">



                        <img src="${esc(pic)}" alt="${esc(p.playerName)}" onerror="this.style.display='none';this.nextElementSibling.style.display='grid';">



                        <span class="avatar-fallback" style="display:none;width:100%;height:100%;place-items:center;background:#14221a;color:#b4ff2c;font-size:14px;font-weight:700;">${esc(initials)}</span>



                    </span>



                    <span class="squad-card-info">



                        <span class="squad-card-l1">



                            <b>${esc(p.playerName)}</b>



                            ${formattedPos ? `<span class="pos">${esc(formattedPos)}</span>` : ''}



                        </span>



                        <span class="squad-card-l2">



                            <span>Bat: <strong>${esc(p.battingStyle || 'Right-Hand')}</strong></span>



                            <i>&bull;</i>



                            <span>Bowl: <strong>${esc(p.bowlingStyle || '—')}</strong></span>



                        </span>



                    </span>



                    <span class="squad-rl" data-r="${canonRole}">${esc(roleLabel)}</span>



                </button>



            `;



        }).join('');







        // Card click toggles selection



        listEl.querySelectorAll('.squad-player-card').forEach(card => {



            card.addEventListener('click', () => {



                const pid = card.dataset.id;



                const isSelected = !activeSquadModalData.selectedIds.has(pid);



                togglePlayerSelection(pid, isSelected, card);



            });



        });



    }







    function togglePlayerSelection(playerID, isSelected, rowElement) {



        if (isSelected) {



            if (activeSquadModalData.selectedIds.size >= 25) {



                toast('Squad limit reached (25 players maximum)', 'error');



                return;



            }



            activeSquadModalData.selectedIds.add(playerID);



            if (rowElement) {



                rowElement.classList.add('selected');



                rowElement.setAttribute('aria-checked', 'true');



            }



        } else {



            activeSquadModalData.selectedIds.delete(playerID);



            if (rowElement) {



                rowElement.classList.remove('selected');



                rowElement.setAttribute('aria-checked', 'false');



            }



        }



        updateSquadSelectorView();



    }







    async function handleSaveSquad(isFinal = true) {



        const { seriesId, teamName, selectedIds, roster } = activeSquadModalData;



        const btnSave = document.getElementById('ss-btn-save');



        const btnDraft = document.getElementById('ss-btn-draft');



        if (btnSave) btnSave.disabled = true;



        if (btnDraft) btnDraft.disabled = true;







        if (isFinal) {



            if (selectedIds.size < 11) {



                toast('A minimum of 11 players is required to finalize squad', 'error');



                if (btnSave) btnSave.disabled = false;



                if (btnDraft) btnDraft.disabled = false;



                return;



            }







            const hasKeeper = Array.from(selectedIds).some(id => {



                const p = roster.find(item => item.playerID === id);



                const r = (p?.playerRole || '').toLowerCase();



                return r.includes('keep') || r.includes('wk');



            });



            if (!hasKeeper) {



                toast('Squad must include at least one wicket-keeper', 'error');



                if (btnSave) btnSave.disabled = false;



                if (btnDraft) btnDraft.disabled = false;



                return;



            }







            const confirmed = window.confirm(`Finalize and submit tournament squad with ${selectedIds.size} players for ${teamName}?\n\nOnce finalized, this squad cannot be edited.`);



            if (!confirmed) {



                if (btnSave) btnSave.disabled = false;



                if (btnDraft) btnDraft.disabled = false;



                return;



            }



        }







        try {



            const url = isFinal ? `/api/series/${seriesId}/squad/own/submit` : `/api/series/${seriesId}/squad/own`;



            const method = isFinal ? 'POST' : 'PUT';



            const res = await fetch(url, {



                method: method,



                headers: authHeaders(),



                body: JSON.stringify({ playerIDs: Array.from(selectedIds) })



            });







            const data = await res.json();



            if (!res.ok) throw new Error(data.error || 'Failed to update squad selection');







            if (isFinal) {



                toast(`Finalized & submitted ${teamName} tournament squad (${selectedIds.size} players)!`);



                const formView = document.getElementById('ss-form-view');



                const doneView = document.getElementById('ss-done-view');



                if (formView && doneView) {



                    const doneTitle = document.getElementById('ss-done-title');



                    const doneDesc = document.getElementById('ss-done-desc');



                    if (doneTitle) doneTitle.textContent = `${teamName} Squad Submitted`;



                    if (doneDesc) doneDesc.textContent = `${selectedIds.size} players submitted for ${teamName}. The squad is locked and recorded in the tournament database.`;



                    formView.hidden = true;



                    doneView.hidden = false;



                } else {



                    closeModal('squadSelectModal');



                }



            } else {



                toast(`Saved ${teamName} squad draft (${selectedIds.size} players)`);



                closeModal('squadSelectModal');



            }



            await loadSeries();



        } catch (err) {



            console.error('Error saving squad:', err);



            toast(err.message, 'error');



        } finally {



            if (btnSave) btnSave.disabled = false;



            if (btnDraft) btnDraft.disabled = false;



        }



    }







    // ── VIEW FULL SQUADS MODAL (Two-Pane Split Layout - Redesign) ──







    const POS_ORDER = { "Top order": 0, "Middle order": 1, "Lower order": 2, "Tail": 3 };



    const ROLE_L = {



        Batsman: "Batsman",



        Bowler: "Bowler",



        AllRounder: "All-rounder",



        WicketKeeper: "Wicket-keeper"



    };



    const COL = {

        WicketKeeper: "var(--lime, #b4ff2c)",

        Batsman: "var(--sky, #6fd3ff)",

        AllRounder: "var(--amber, #ffb84d)",

        Bowler: "var(--rose, #ff8fa3)"

    };



    const KIT_COLORS = {



        pakistan: "#0f5c2e",



        india: "#1d4fa8",



        england: "#c8102e",



        australia: "#002b49",



        "south africa": "#007a4d",



        "new zealand": "#000000",



        "west indies": "#7b002c",



        "sri lanka": "#002366",



        "bangladesh": "#006a4e",



        afghanistan: "#002b49"



    };







    function bustSvg(teamName, w, visible = false) {



        const tLower = (teamName || '').toLowerCase();



        let c = "#2a3b30";



        for (const [k, v] of Object.entries(KIT_COLORS)) {



            if (tLower.includes(k)) { c = v; break; }



        }



        const disp = visible ? 'display:block;' : 'display:none;';



        return `<svg class="bust-fallback" viewBox="0 0 120 130" width="${w || 56}" aria-hidden="true" style="${disp}">



            <path d="M8 130c0-30 22-44 52-44s52 14 52 44Z" fill="${c}"/>



            <path d="M44 88l16 14 16-14" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="3" stroke-linejoin="round"/>



            <rect x="50" y="68" width="20" height="22" rx="8" fill="#8d9a92"/>



            <ellipse cx="60" cy="46" rx="21" ry="25" fill="#a0aca4"/>



            <path d="M39 42c0-16 9-24 21-24s21 8 21 24c-4-9-10-13-21-13s-17 4-21 13Z" fill="#1c2420"/>



        </svg>`;



    }







    function normalizeRole(role) {



        const r = (role || '').toLowerCase();



        if (r.includes('keep') || r.includes('wk')) return 'WicketKeeper';



        if (r.includes('bowl')) return 'Bowler';



        if (r.includes('all')) return 'AllRounder';



        return 'Batsman';



    }







    function sortSquadList(list) {



        return list.slice().sort((a, b) => {



            const pa = POS_ORDER[a.battingPosition] !== undefined ? POS_ORDER[a.battingPosition] : 99;



            const pb = POS_ORDER[b.battingPosition] !== undefined ? POS_ORDER[b.battingPosition] : 99;



            return (pa - pb) || (a.playerID - b.playerID);



        });



    }







    async function openSquadViewModal(seriesId) {



        const scrollContainer = document.getElementById('sv-scroll');



        const teamsContainer = document.getElementById('sv-team-tabs');







        if (scrollContainer) scrollContainer.innerHTML = '<div class="state"><div class="spinner" aria-hidden="true"></div><p>Loading confirmed squads...</p></div>';



        if (teamsContainer) teamsContainer.innerHTML = '';







        openModal('squadViewModal');







        try {



            const res = await fetch(`/api/series/${seriesId}`, { headers: authHeaders() });



            if (!res.ok) throw new Error('Failed to load series details');



            const series = await res.json();







            activeSquadViewData.seriesId = seriesId;



            activeSquadViewData.series = series;







            const nameEl = document.getElementById('sv-series-name');



            if (nameEl) nameEl.textContent = series.seriesName || 'Tournament';







            const metaContainer = document.getElementById('sv-series-meta');



            if (metaContainer) {



                metaContainer.innerHTML = `



                    <span class="tag">${esc(series.seriesType || 'Tournament')}</span>



                    <span class="tag">${(series.teams || []).length} Teams</span>



                `;



            }







            const teams = series.teams || [];



            if (!teams.length) {



                if (scrollContainer) scrollContainer.innerHTML = '<div class="state"><p>No participating teams configured for this series.</p></div>';



                return;



            }







            activeSquadViewData.activeTeamName = teams[0].teamName;







            renderSquadViewTeams();



            renderSquadViewContent();







            // Bind CSV Export



            const btnCsv = document.getElementById('sv-btn-export-csv');



            if (btnCsv) {



                btnCsv.onclick = handleExportSquadCSV;



            }



        } catch (err) {



            console.error('Error opening squad view:', err);



            if (scrollContainer) scrollContainer.innerHTML = '<div class="state"><p>Could not load squads. Please try again.</p></div>';



        }



    }







    function renderSquadViewTeams() {



        const { series, activeTeamName } = activeSquadViewData;



        const tabsContainer = document.getElementById('sv-team-tabs');



        if (!series || !series.teams || !tabsContainer) return;







        tabsContainer.innerHTML = series.teams.map((t) => {



            const isSel = (t.teamName || '').toLowerCase() === (activeTeamName || '').toLowerCase();



            const count = t.squad ? t.squad.length : (t.squadCount || 0);



            const crest = getTeamCrest(t.teamName, t.teamLogo);



            const status = t.squadStatus || (count > 0 ? 'Finalized' : 'Not selected');



            const countLabel = count + (count === 1 ? ' player' : ' players');







            return `



                <button type="button" class="team ${isSel ? 'active' : ''}" role="tab" data-team="${esc(t.teamName)}" aria-selected="${isSel}">



                    <span class="fl">



                        <img src="${esc(crest)}" alt="${esc(t.teamName)}" onerror="this.src='dummy.png'">



                    </span>



                    <span>



                        <b>${esc(t.teamName)}</b>



                        <span class="sub">



                            <span class="tnum">${countLabel}</span>



                            <span class="sq" data-s="${esc(status)}"><i></i>${esc(status)}</span>



                        </span>



                    </span>



                </button>



            `;



        }).join('');







        tabsContainer.querySelectorAll('.team').forEach(tab => {



            tab.addEventListener('click', () => {



                tabsContainer.querySelectorAll('.team').forEach(t => {



                    t.classList.remove('active');



                    t.setAttribute('aria-selected', 'false');



                });



                tab.classList.add('active');



                tab.setAttribute('aria-selected', 'true');



                activeSquadViewData.activeTeamName = tab.dataset.team;



                renderSquadViewContent();



            });



        });



    }







    function renderSquadViewContent() {



        const { series, activeTeamName } = activeSquadViewData;



        const scrollContainer = document.getElementById('sv-scroll');



        if (!series || !series.teams || !scrollContainer) return;







        const team = series.teams.find(t => (t.teamName || '').toLowerCase() === (activeTeamName || '').toLowerCase());



        if (!team) {



            scrollContainer.innerHTML = '<div class="state"><p>Team not found.</p></div>';



            return;



        }







        const squad = team.squad || [];







        // 1. Update Squad Summary & Role Breakdown in Left Pane of View Squad Modal
        const squadCount = squad.length;
        const totalEl = document.getElementById('sv-stat-total');
        if (totalEl) totalEl.textContent = squadCount;

        const badgeEl = document.getElementById('sv-stat-badge');
        if (badgeEl) {
            if (squadCount >= 11) {
                badgeEl.textContent = 'Squad Ready';
                badgeEl.className = 'sv-squad-status-badge sv-badge-ready';
            } else if (squadCount > 0) {
                badgeEl.textContent = `${squadCount} / 11 Min`;
                badgeEl.className = 'sv-squad-status-badge sv-badge-partial';
            } else {
                badgeEl.textContent = 'Not Selected';
                badgeEl.className = 'sv-squad-status-badge sv-badge-empty';
            }
        }

        const cntWk = squad.filter(p => normalizeRole(p.playerRole) === "WicketKeeper").length;
        const cntBat = squad.filter(p => normalizeRole(p.playerRole) === "Batsman").length;
        const cntAr = squad.filter(p => normalizeRole(p.playerRole) === "AllRounder").length;
        const cntBowl = squad.filter(p => normalizeRole(p.playerRole) === "Bowler").length;

        // Update segmented distribution meter
        const segWk = document.getElementById('sv-seg-wk');
        const segBat = document.getElementById('sv-seg-bat');
        const segAr = document.getElementById('sv-seg-ar');
        const segBowl = document.getElementById('sv-seg-bowl');

        if (segWk && segBat && segAr && segBowl) {
            if (squadCount > 0) {
                const pWk = Math.round((cntWk / squadCount) * 100);
                const pBat = Math.round((cntBat / squadCount) * 100);
                const pAr = Math.round((cntAr / squadCount) * 100);
                const pBowl = Math.max(0, 100 - pWk - pBat - pAr);

                segWk.style.width = `${pWk}%`;
                segWk.title = `Keepers: ${cntWk} (${pWk}%)`;
                segBat.style.width = `${pBat}%`;
                segBat.title = `Batters: ${cntBat} (${pBat}%)`;
                segAr.style.width = `${pAr}%`;
                segAr.title = `All-rounders: ${cntAr} (${pAr}%)`;
                segBowl.style.width = `${pBowl}%`;
                segBowl.title = `Bowlers: ${cntBowl} (${pBowl}%)`;
            } else {
                segWk.style.width = '0%';
                segBat.style.width = '0%';
                segAr.style.width = '0%';
                segBowl.style.width = '0%';
            }
        }

        // Render detailed role cards
        const rolesEl = document.getElementById('sv-roles');
        if (rolesEl) {
            const roleConfigs = [
                { id: "WicketKeeper", name: "Wicket-keepers", count: cntWk, desc: "Specialist keepers" },
                { id: "Batsman", name: "Batters", count: cntBat, desc: "Top & middle order" },
                { id: "AllRounder", name: "All-rounders", count: cntAr, desc: "Batting & bowling" },
                { id: "Bowler", name: "Bowlers", count: cntBowl, desc: "Pace & spin attack" }
            ];

            rolesEl.innerHTML = roleConfigs.map(r => {
                const pct = squadCount > 0 ? Math.round((r.count / squadCount) * 100) : 0;
                const isWarn = (squadCount > 0 && r.id === "WicketKeeper" && r.count < 1);
                return `
                    <div class="sv-role-card ${isWarn ? 'warn' : ''}" style="--c:${COL[r.id]}">
                        <div class="sv-role-card-hd">
                            <span class="sv-role-indicator">
                                <i style="background:${COL[r.id]}"></i>
                                <span class="sv-role-name">${r.name}</span>
                            </span>
                            <span class="sv-role-right">
                                <small class="sv-role-pct tnum">${pct}%</small>
                                <b class="tnum sv-role-num">${r.count}</b>
                            </span>
                        </div>
                        <div class="sv-role-bar-track">
                            <div class="sv-role-bar-fill" style="width: ${pct}%; background: ${COL[r.id]}"></div>
                        </div>
                    </div>
                `;
            }).join('');
        }







        // 2. Render Cards Grid or Empty State in Right Scroll Container



        if (!squad.length) {



            scrollContainer.innerHTML = `



                <div class="empty">



                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">



                        <circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M17 14.2c2.4 0 4 1.7 4 4.2"/>



                    </svg>



                    <b>No squad selected yet</b>



                    <span>${esc(team.teamName)} has not picked players for this series. The manager can submit a squad from the Series page.</span>



                </div>



            `;



            return;



        }







        const sorted = sortSquadList(squad);



        scrollContainer.scrollTop = 0;



        scrollContainer.innerHTML = `



            <div class="grid">



                ${sorted.map((p, idx) => {



                    const normR = normalizeRole(p.playerRole);



                    const pic = p.playerPic || `Players Pics/${p.playerName}.png`;



                    const pos = (p.battingPositionLabel || p.battingPosition || 'Middle order')
                        .toString().replace(/_/g, ' ').toLowerCase().replace(/\b\w/g, c => c.toUpperCase());



                    const bat = p.battingStyle || 'Right-Hand';



                    const bowl = p.bowlingStyle || '—';



                    const roleLabel = ROLE_L[normR] || normR;







                    return `



                        <article class="c" data-r="${normR}" style="--i:${idx}">



                            <span class="av">



                                <img src="${esc(pic)}" alt="${esc(p.playerName)}" loading="lazy" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.style.display='block';">



                                ${bustSvg(team.teamName, 56, false)}



                            </span>



                            <div class="ci">



                                <span class="pc-no tnum" aria-hidden="true">${String(idx + 1).padStart(2, '0')}</span>



                                <b title="${esc(p.playerName)}">${esc(p.playerName)}</b>



                                <span class="rl">${esc(roleLabel)} <em>· ${esc(pos)}</em></span>



                                <small>Bat: ${esc(bat)}${bowl !== '—' ? `<br>Bowl: ${esc(bowl)}` : ''}</small>



                            </div>



                        </article>



                    `;



                }).join('')}



            </div>



        `;



    }







    function handleExportSquadCSV() {



        const { series, activeTeamName } = activeSquadViewData;



        if (!series || !series.teams) return;







        const team = series.teams.find(t => (t.teamName || '').toLowerCase() === (activeTeamName || '').toLowerCase());



        if (!team || !team.squad || !team.squad.length) {



            toast('No squad available to copy for ' + (team ? team.teamName : 'selected team') + '.', 'error');



            return;



        }







        const q = s => '"' + String(s || '').replace(/"/g, '""') + '"';



        const headers = ["Series", "Team", "Player", "Role", "Batting position", "Batting style", "Bowling style"].join(",");



        const rows = sortSquadList(team.squad).map(p => {



            const normR = normalizeRole(p.playerRole);



            const roleLabel = ROLE_L[normR] || normR;



            return [



                series.seriesName,



                team.teamName,



                p.playerName,



                roleLabel,



                p.battingPosition || 'Middle order',



                p.battingStyle || 'Right-Hand',



                p.bowlingStyle || '—'



            ].map(q).join(",");



        });







        const text = [headers].concat(rows).join("\n");



        const done = () => toast('Squad copied as CSV. Paste it into your spreadsheet.');



        const fb = () => {



            const a = document.createElement('textarea');



            a.value = text;



            a.style.position = 'fixed';



            a.style.opacity = '0';



            document.body.appendChild(a);



            a.select();



            try {



                document.execCommand('copy');



                done();



            } catch (e) {



                toast('Copy blocked by browser. Please export from spreadsheet.', 'error');



            }



            document.body.removeChild(a);



        };







        if (navigator.clipboard && navigator.clipboard.writeText) {



            navigator.clipboard.writeText(text).then(done, fb);



        } else {



            fb();



        }



    }







    window.CricketRefresh = () => { loadSeries(); };



    window.CricketSeries = {



        openCreateModal: openCreateSeriesModal,



        openEditModal: openEditSeriesModal,



        openSquadSelector: openSquadSelectorModal,



        openSquadView: openSquadViewModal



    };







    document.addEventListener('DOMContentLoaded', init);



})();



