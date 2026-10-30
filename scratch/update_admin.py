with open('admin.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Normalize newlines
c = c.replace('\r\n', '\n')

# 1. Update header description & tabs
t1 = """                <h1>System <span>Administration</span></h1>
                <p>Manage team managers, invitations, platform branding, and tournament lifecycles.</p>
            </div>
        </section>

        <!-- Navigation Tabs -->
        <div class="tabs" role="tablist" aria-label="Administration sections">
            <button class="tab" role="tab" id="tab-btn-managers" aria-selected="true" aria-controls="panel-managers" type="button" onclick="switchTab('managers')">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="9" cy="8" r="3.2"/>
                    <path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5M17 8v6M14 11h6"/>
                </svg>
                Manager Accounts &amp; Invitations
            </button>
            <button class="tab" role="tab" id="tab-btn-branding" aria-selected="false" aria-controls="panel-branding" type="button" tabindex="-1" onclick="switchTab('branding')">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.7-.8 1.7-1.7 0-.5-.2-.9-.5-1.3-.3-.4-.5-.8-.5-1.3 0-1 .8-1.7 1.8-1.7H16a5 5 0 0 0 5-5c0-3.9-4-7-9-7Z"/>
                    <circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="14.5" cy="7" r="1"/>
                </svg>
                Platform Branding
            </button>
            <button class="tab" role="tab" id="tab-btn-tournaments" aria-selected="false" aria-controls="panel-tournaments" type="button" tabindex="-1" onclick="switchTab('tournaments')">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.45 1-1 1H8c-.55 0-1 .45-1 1v3h10v-3c0-.55-.45-1-1-1h-1c-.55 0-1-.45-1-1v-2.34M7 4h10v6c0 2.76-2.24 5-5 5s-5-2.24-5-5V4Z"/>
                </svg>
                Series &amp; Tournaments Status
            </button>
        </div>"""

r1 = """                <h1>System <span>Administration</span></h1>
                <p>Manage team managers, invitations, and platform branding.</p>
            </div>
        </section>

        <!-- Navigation Tabs -->
        <div class="tabs" role="tablist" aria-label="Administration sections">
            <button class="tab" role="tab" id="tab-btn-managers" aria-selected="true" aria-controls="panel-managers" type="button" onclick="switchTab('managers')">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="9" cy="8" r="3.2"/>
                    <path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5M17 8v6M14 11h6"/>
                </svg>
                Manager Accounts &amp; Invitations
            </button>
            <button class="tab" role="tab" id="tab-btn-branding" aria-selected="false" aria-controls="panel-branding" type="button" tabindex="-1" onclick="switchTab('branding')">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.7-.8 1.7-1.7 0-.5-.2-.9-.5-1.3-.3-.4-.5-.8-.5-1.3 0-1 .8-1.7 1.8-1.7H16a5 5 0 0 0 5-5c0-3.9-4-7-9-7Z"/>
                    <circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="14.5" cy="7" r="1"/>
                </svg>
                Platform Branding
            </button>
        </div>"""

assert t1 in c, "t1 not found!"
c = c.replace(t1, r1, 1)

# 2. Remove panel-tournaments
t2_start = "        <!-- ========================================== -->\n        <!-- TAB 3: TOURNAMENTS STATUS                  -->\n        <!-- ========================================== -->"
t2_end = "    </div>\n\n    <!-- Centered Toast Notification -->"

idx_panel_start = c.find(t2_start)
idx_panel_end = c.find(t2_end)
assert idx_panel_start != -1 and idx_panel_end != -1, "t2 not found!"
c = c[:idx_panel_start] + c[idx_panel_end:]

# 3. Update switchTab and tabList
t3 = """            const tabButtons = {
                managers: $('tab-btn-managers'),
                branding: $('tab-btn-branding'),
                tournaments: $('tab-btn-tournaments')
            };
            const tabPanels = {
                managers: $('panel-managers'),
                branding: $('panel-branding'),
                tournaments: $('panel-tournaments')
            };

            Object.keys(tabButtons).forEach(k => {
                const btn = tabButtons[k];
                const panel = tabPanels[k];
                const isSelected = k === tabName;
                if (btn) {
                    btn.setAttribute('aria-selected', String(isSelected));
                    btn.tabIndex = isSelected ? 0 : -1;
                }
                if (panel) {
                    panel.style.display = isSelected ? (k === 'branding' ? 'block' : 'grid') : 'none';
                }
            });

            if (tabName === 'managers') loadManagersAndInvites();
            if (tabName === 'branding') loadBranding();
            if (tabName === 'tournaments') loadSeriesLifecycle();
        };

        // Keyboard arrow navigation on tabs
        const tabList = ['managers', 'branding', 'tournaments'];"""

r3 = """            const tabButtons = {
                managers: $('tab-btn-managers'),
                branding: $('tab-btn-branding')
            };
            const tabPanels = {
                managers: $('panel-managers'),
                branding: $('panel-branding')
            };

            Object.keys(tabButtons).forEach(k => {
                const btn = tabButtons[k];
                const panel = tabPanels[k];
                const isSelected = k === tabName;
                if (btn) {
                    btn.setAttribute('aria-selected', String(isSelected));
                    btn.tabIndex = isSelected ? 0 : -1;
                }
                if (panel) {
                    panel.style.display = isSelected ? (k === 'branding' ? 'block' : 'grid') : 'none';
                }
            });

            if (tabName === 'managers') loadManagersAndInvites();
            if (tabName === 'branding') loadBranding();
        };

        // Keyboard arrow navigation on tabs
        const tabList = ['managers', 'branding'];"""

assert t3 in c, "t3 not found!"
c = c.replace(t3, r3, 1)

# 4. Remove TAB 3 javascript
t4_start = "        // -------------------------------------------------------------\n        // TAB 3: Series Lifecycle\n        // -------------------------------------------------------------"
t4_end = "        // Initial Load\n        loadTeams();"

idx_start = c.find(t4_start)
idx_end = c.find(t4_end)
assert idx_start != -1 and idx_end != -1, "tab 3 js not found!"
c = c[:idx_start] + c[idx_end:]

with open('admin.html', 'w', encoding='utf-8', newline='') as f:
    f.write(c.replace('\n', '\r\n'))

print('admin.html updated successfully!')
