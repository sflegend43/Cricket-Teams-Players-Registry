import re

# 1. Update series.html
with open('series.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Target squadViewModal's left pane squad mix block
pattern_html = r'(<div class="meta" id="sv-series-meta">\s*<span class="tag" id="sv-type-tag">Tournament</span>\s*</div>\s*)<div>\s*<div class="lbl">Squad mix</div>\s*<div class="roles" id="sv-roles"></div>\s*</div>'

replacement_html = r'''\1<div class="sv-mix-container">
                    <!-- Total Squad Strength Summary Card -->
                    <div class="sv-squad-summary-card">
                        <div class="sv-sum-top">
                            <div class="sv-sum-info">
                                <span class="sv-sum-label">SQUAD STRENGTH</span>
                                <div class="sv-sum-num-row">
                                    <b class="tnum sv-sum-count" id="sv-stat-total">0</b>
                                    <span class="sv-sum-unit">Players selected</span>
                                </div>
                            </div>
                            <span class="sv-squad-status-badge" id="sv-stat-badge">Squad Ready</span>
                        </div>
                        <!-- Segmented distribution meter -->
                        <div class="sv-seg-meter" id="sv-seg-meter" title="Squad Role Composition">
                            <span id="sv-seg-wk" style="width: 0%; background: var(--lime, #b4ff2c);" title="Keepers"></span>
                            <span id="sv-seg-bat" style="width: 0%; background: var(--sky, #6fd3ff);" title="Batters"></span>
                            <span id="sv-seg-ar" style="width: 0%; background: var(--amber, #ffb84d);" title="All-rounders"></span>
                            <span id="sv-seg-bowl" style="width: 0%; background: var(--rose, #ff8fa3);" title="Bowlers"></span>
                        </div>
                    </div>

                    <!-- Role Composition Breakdown -->
                    <div class="sv-breakdown-section">
                        <div class="lbl">Role Composition</div>
                        <div class="sv-role-list" id="sv-roles"></div>
                    </div>
                </div>'''

new_html, count_html = re.subn(pattern_html, replacement_html, html)
print(f"series.html matches replaced: {count_html}")

with open('series.html', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(new_html)

# 2. Update series.js
with open('series.js', 'r', encoding='utf-8') as f:
    js = f.read()

pattern_js = r'// 1\. Update 2x2 Squad Mix in the Left Pane\s*const rolesEl = document\.getElementById\(\'sv-roles\'\);[\s\S]*?rolesEl\.innerHTML = RL\.map\(r => \{[\s\S]*?\}\)\.join\(\'\'\);\s*\}'

replacement_js = '''// 1. Update Squad Summary & Role Breakdown in Left Pane of View Squad Modal
        const squadCount = squad.length;
        const totalEl = document.getElementById('sv-stat-total');
        if (totalEl) totalEl.textContent = squadCount;

        const badgeEl = document.getElementById('sv-stat-badge');
        if (badgeEl) {
            if (squadCount >= 11) {
                badgeEl.textContent = 'Squad Ready';
                badgeEl.className = 'sv-squad-status-badge ready';
            } else if (squadCount > 0) {
                badgeEl.textContent = `${squadCount} / 11 Min`;
                badgeEl.className = 'sv-squad-status-badge partial';
            } else {
                badgeEl.textContent = 'Not Selected';
                badgeEl.className = 'sv-squad-status-badge empty';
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
        }'''

new_js, count_js = re.subn(pattern_js, replacement_js, js)
print(f"series.js matches replaced: {count_js}")

with open('series.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(new_js)

# 3. Update app.css
with open('app.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Update .squad-view-dialog .side padding & gap
pattern_side = r'(\.squad-view-dialog \.side\s*\{[\s\S]*?gap:\s*)\d+px;([\s\S]*?padding:\s*)\d+px;'
replacement_side = r'\g<1>14px;\g<2>20px 22px;'
css, count_side = re.subn(pattern_side, replacement_side, css)
print(f"app.css side padding/gap replaced: {count_side}")

# Append new styles for sv-mix components before the end of .squad-view-dialog section
sv_styles = """
/* Upgraded View Squad Window Mix Design */
.sv-mix-container {
    display: flex;
    flex-direction: column;
    gap: 12px;
    width: 100%;
}

.sv-squad-summary-card {
    padding: 11px 13px;
    border-radius: 13px;
    background: linear-gradient(180deg, rgba(15, 23, 18, 0.8), rgba(11, 17, 13, 0.85));
    border: 1px solid #1e2b22;
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.sv-sum-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}

.sv-sum-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted, #98a89d);
    display: block;
    margin-bottom: 2px;
}

.sv-sum-num-row {
    display: flex;
    align-items: baseline;
    gap: 5px;
}

.sv-sum-count {
    font-size: 22px;
    line-height: 1;
    font-weight: 800;
    color: var(--lime, #b4ff2c);
    letter-spacing: -0.02em;
}

.sv-sum-unit {
    font-size: 12px;
    font-weight: 600;
    color: #cfd9d2;
}

.sv-squad-status-badge {
    font-size: 11px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 999px;
    background: rgba(180, 255, 44, 0.12);
    border: 1px solid rgba(180, 255, 44, 0.35);
    color: var(--lime, #b4ff2c);
}

.sv-squad-status-badge.partial {
    background: rgba(255, 184, 77, 0.12);
    border-color: rgba(255, 184, 77, 0.35);
    color: var(--amber, #ffb84d);
}

.sv-squad-status-badge.empty {
    background: rgba(255, 255, 255, 0.05);
    border-color: rgba(255, 255, 255, 0.12);
    color: var(--muted, #98a89d);
}

.sv-seg-meter {
    height: 5px;
    border-radius: 3px;
    background: #0f1712;
    border: 1px solid #1e2b22;
    display: flex;
    overflow: hidden;
    width: 100%;
}

.sv-seg-meter span {
    height: 100%;
    transition: width 0.3s ease;
}

.sv-breakdown-section {
    display: flex;
    flex-direction: column;
    gap: 7px;
}

.sv-breakdown-section .lbl {
    font-size: 10.5px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted, #98a89d);
    font-weight: 700;
}

.sv-role-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    width: 100%;
}

.sv-role-card {
    display: flex;
    flex-direction: column;
    gap: 5px;
    padding: 8px 11px;
    border-radius: 11px;
    background: #0f1712;
    border: 1px solid #1e2b22;
    transition: border-color 0.15s, background 0.15s;
}

.sv-role-card:hover {
    border-color: #2a3b30;
    background: #131c16;
}

.sv-role-card.warn {
    border-color: rgba(255, 184, 77, 0.45);
    background: rgba(255, 184, 77, 0.06);
}

.sv-role-card-hd {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}

.sv-role-indicator {
    display: flex;
    align-items: center;
    gap: 7px;
}

.sv-role-indicator i {
    width: 8px;
    height: 8px;
    border-radius: 2.5px;
    flex: none;
}

.sv-role-name {
    font-size: 12.5px;
    font-weight: 600;
    color: #f3f7f1;
}

.sv-role-right {
    display: flex;
    align-items: baseline;
    gap: 6px;
}

.sv-role-pct {
    font-size: 10.5px;
    color: #8c9e92;
    font-weight: 500;
}

.sv-role-num {
    font-size: 13.5px;
    font-weight: 700;
    color: #fff;
}

.sv-role-card.warn .sv-role-num {
    color: var(--amber, #ffb84d);
}

.sv-role-bar-track {
    height: 3px;
    border-radius: 2px;
    background: rgba(255, 255, 255, 0.05);
    overflow: hidden;
    width: 100%;
}

.sv-role-bar-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 0.3s ease;
}
"""

css += "\n" + sv_styles
with open('app.css', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(css)
print("app.css updated successfully!")
