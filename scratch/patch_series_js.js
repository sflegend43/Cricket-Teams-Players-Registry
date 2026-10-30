const fs = require('fs');

let code = fs.readFileSync('series.js', 'utf8');

// 1. In setupEventListeners, replace from `// Create Series Button` down to `// Delete confirmation`
const searchStart = '// Create Series Button';
const searchEnd = '// Delete confirmation';

const idx1 = code.indexOf(searchStart);
const idx2 = code.indexOf(searchEnd);

if (idx1 === -1 || idx2 === -1) {
    console.error('Could not find search markers in setupEventListeners!');
    process.exit(1);
}

const newListeners = `// Create Series Button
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

        // Series Type change
        const typeSelect = document.getElementById('sf-type');
        if (typeSelect) {
            typeSelect.addEventListener('change', () => {
                const rule = getActiveRule();
                if (rule.max !== null && selectedTeamsSet.size > rule.max) {
                    const arr = Array.from(selectedTeamsSet).slice(0, rule.max);
                    selectedTeamsSet = new Set(arr);
                    toast(\`Selection adjusted to \${rule.max} teams for \${typeSelect.value}\`);
                }
                renderFilteredTeams();
            });
        }

        // Status change
        const statusSelect = document.getElementById('sf-status');
        if (statusSelect) {
            statusSelect.addEventListener('change', updateStatusDot);
        }

        // Teams search input
        const teamSearch = document.getElementById('sf-team-search');
        if (teamSearch) {
            teamSearch.addEventListener('input', (e) => {
                teamFilterQuery = e.target.value.trim().toLowerCase();
                renderFilteredTeams();
            });
        }

        // Select All Teams Button
        const selectAllBtn = document.getElementById('sf-select-all-btn');
        if (selectAllBtn) {
            selectAllBtn.addEventListener('click', () => {
                const rule = getActiveRule();
                const q = (teamFilterQuery || '').toLowerCase();
                const filtered = allTeams.filter(t => {
                    if (!q) return true;
                    return \`\${t.teamName || ''} \${t.country || ''}\`.toLowerCase().includes(q);
                });

                if (rule.max !== null) {
                    selectedTeamsSet.clear();
                    filtered.slice(0, rule.max).forEach(t => selectedTeamsSet.add(t.teamName));
                    if (filtered.length > rule.max) {
                        toast(\`Selected first \${rule.max} teams (\${rule.hint})\`);
                    }
                } else {
                    filtered.forEach(t => selectedTeamsSet.add(t.teamName));
                }
                renderFilteredTeams();
            });
        }

        // Clear All Teams Button
        const clearAllBtn = document.getElementById('sf-clear-all-btn');
        if (clearAllBtn) {
            clearAllBtn.addEventListener('click', () => {
                selectedTeamsSet.clear();
                renderFilteredTeams();
            });
        }

        // Inline input error clearance
        const nameInput = document.getElementById('sf-name');
        if (nameInput) {
            nameInput.addEventListener('input', () => {
                if (nameInput.value.trim().length > 0) {
                    const nameFld = document.getElementById('sf-name-fld');
                    if (nameFld) nameFld.classList.remove('bad');
                }
            });
        }

        const seasonInput = document.getElementById('sf-season');
        if (seasonInput) {
            seasonInput.addEventListener('input', () => {
                const val = seasonInput.value.trim();
                if (!val || /^(19|20)\\d{2}(\\/\\d{2})?$/.test(val)) {
                    const seasonFld = document.getElementById('sf-season-fld');
                    if (seasonFld) seasonFld.classList.remove('bad');
                }
            });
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

        `;

code = code.substring(0, idx1) + newListeners.replace(/\n/g, '\r\n') + code.substring(idx2);

// 2. In CREATE / EDIT SERIES MODAL, replace from `// ── CREATE / EDIT SERIES MODAL ──` down to `// ── DELETE SERIES ──`
const modalStart = '// ── CREATE / EDIT SERIES MODAL ──';
const modalEnd = '// ── DELETE SERIES ──';

const mIdx1 = code.indexOf(modalStart);
const mIdx2 = code.indexOf(modalEnd);

if (mIdx1 === -1 || mIdx2 === -1) {
    console.error('Could not find modal section markers!');
    process.exit(1);
}

const newModalCode = `// ── CREATE / EDIT SERIES MODAL ──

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
            counterEl.textContent = \`\${count} of \${allTeams.length} selected\`;
            const isBad = isSubmitted && (count < rule.min || (rule.max !== null && count > rule.max));
            counterEl.classList.toggle('bad', isBad);
        }

        if (hintEl) {
            hintEl.textContent = rule.hint;
            const isBad = isSubmitted && (count < rule.min || (rule.max !== null && count > rule.max));
            hintEl.classList.toggle('bad', isBad);
        }
    }

    function updateStatusDot() {
        const statusSelect = document.getElementById('sf-status');
        const dot = document.getElementById('sf-status-dot');
        if (!statusSelect || !dot) return;
        const val = (statusSelect.value || '').toLowerCase();
        if (val === 'upcoming') {
            dot.style.background = '#B7FF2A';
            dot.style.color = '#B7FF2A';
        } else if (val === 'running') {
            dot.style.background = '#FFA726';
            dot.style.color = '#FFA726';
        } else {
            dot.style.background = '#8A9A90';
            dot.style.color = '#8A9A90';
        }
    }

    function clearFormErrors() {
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
            const haystack = \`\${t.teamName || ''} \${t.country || ''}\`.toLowerCase();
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

            return \`
                <div class="team-row-card \${isChecked ? 'selected' : ''}" role="checkbox" aria-checked="\${isChecked}" tabindex="0" data-team="\${esc(t.teamName)}">
                    <span class="team-crest-medal">
                        <img src="\${esc(crest)}" alt="\${esc(t.teamName)}" onerror="this.onerror=null;this.src='dummy.png';">
                    </span>
                    <div class="team-row-meta">
                        <b>\${esc(t.teamName)}</b>
                        <span>
                            <img src="\${esc(flag)}" alt="\${esc(t.country)}" class="team-flag-mini" onerror="this.style.display='none';">
                            \${esc(t.country)}
                        </span>
                    </div>
                    <span class="team-cb-indicator" aria-hidden="true">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">
                            <path d="m5 12 5 5 9-10"/>
                        </svg>
                    </span>
                </div>
            \`;
        }).join('');

        container.querySelectorAll('.team-row-card').forEach(card => {
            const toggleTeam = () => {
                const teamName = card.dataset.team;
                const rule = getActiveRule();
                const currentlySelected = selectedTeamsSet.has(teamName);

                if (!currentlySelected && rule.max !== null && selectedTeamsSet.size >= rule.max) {
                    toast(\`This series type allows only \${rule.max} teams. Deselect one first.\`, 'error');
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
        if (season && !/^(19|20)\\d{2}(\\/\\d{2})?$/.test(season)) {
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
            toast(rule.hint || \`Please select at least \${rule.min} participating teams\`, 'error');
            return;
        }

        if (rule.max !== null && checkedTeams.length > rule.max) {
            updateTeamsCounterAndHint(true);
            toast(\`This series type allows at most \${rule.max} teams\`, 'error');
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
        };

        try {
            const url = seriesId ? \`/api/series/\${seriesId}\` : '/api/series';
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

    `;

code = code.substring(0, mIdx1) + newModalCode.replace(/\n/g, '\r\n') + code.substring(mIdx2);

fs.writeFileSync('series.js', code, 'utf8');
console.log('Successfully patched series.js!');
