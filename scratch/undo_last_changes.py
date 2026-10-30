# Revert series.html
with open('series.html', 'r', encoding='utf-8') as f:
    c = f.read()

c_norm = c.replace('\r\n', '\n')

curr_html = """                    </div>

                    <!-- Upgraded Squad Mix -->
                    <div class="squad-mix-wrap">
                        <div class="lbl">Squad mix</div>
                        <div class="roles" id="ss-role-mix-strip" aria-label="Role mix"></div>
                    </div>"""

orig_html = """                        <!-- Role Mix Pills -->
                        <div class="squad-mix-strip" id="ss-role-mix-strip" aria-label="Role mix"></div>
                    </div>"""

if curr_html in c_norm:
    c_norm = c_norm.replace(curr_html, orig_html, 1)
    with open('series.html', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(c_norm.replace('\n', '\r\n'))
    print("series.html reverted successfully!")
else:
    print("Warning: curr_html not found in series.html")

# Revert series.js
with open('series.js', 'r', encoding='utf-8') as f:
    js = f.read()

js_norm = js.replace('\r\n', '\n')

curr_top = """    const ROLE_COLORS = {
        WicketKeeper: "var(--lime, #b4ff2c)",
        Batsman: "var(--sky, #6fd3ff)",
        AllRounder: "var(--amber, #ffb84d)",
        Bowler: "var(--rose, #ff8fa3)"
    };

    let activeSquadModalData = {"""

orig_top = "    let activeSquadModalData = {"

if curr_top in js_norm:
    js_norm = js_norm.replace(curr_top, orig_top, 1)
    print("Reverted top ROLE_COLORS in series.js")
else:
    print("Warning: curr_top not found in series.js")

curr_mix = """        // Upgraded Role mix grid
        const mixStrip = document.getElementById('ss-role-mix-strip');
        if (mixStrip) {
            const RL = [
                ["WicketKeeper", "Keepers", cntWk],
                ["Batsman", "Batters", cntBat],
                ["AllRounder", "All-rounders", cntAr],
                ["Bowler", "Bowlers", cntBowl]
            ];
            const hasAny = selected > 0;
            mixStrip.innerHTML = RL.map(r => {
                const isWarn = (hasAny && r[0] === "WicketKeeper" && r[2] < 1);
                return `<div class="ro ${isWarn ? 'warn' : ''}" style="--c:${ROLE_COLORS[r[0]]}">
                    <i aria-hidden="true"></i><span>${r[1]}</span><b class="tnum">${r[2]}</b>
                </div>`;
            }).join('');
        }"""

orig_mix = """        // Role mix strip
        const mixStrip = document.getElementById('ss-role-mix-strip');
        if (mixStrip) {
            const wkWarn = cntWk < 1;
            mixStrip.innerHTML = `
                <span class="squad-mix-pill ${wkWarn ? 'warn' : ''}"><b class="tnum">${cntWk}</b> Keepers</span>
                <span class="squad-mix-pill"><b class="tnum">${cntBat}</b> Batters</span>
                <span class="squad-mix-pill"><b class="tnum">${cntAr}</b> All-rounders</span>
                <span class="squad-mix-pill"><b class="tnum">${cntBowl}</b> Bowlers</span>
            `;
        }"""

if curr_mix in js_norm:
    js_norm = js_norm.replace(curr_mix, orig_mix, 1)
    print("Reverted role mix rendering in series.js")
else:
    print("Warning: curr_mix not found in series.js")

curr_col = """    const COL = ROLE_COLORS;"""
orig_col = """    const COL = {
        WicketKeeper: "var(--lime, #b4ff2c)",
        Batsman: "var(--sky, #6fd3ff)",
        AllRounder: "var(--amber, #ffb84d)",
        Bowler: "var(--rose, #ff8fa3)"
    };"""

if curr_col in js_norm:
    js_norm = js_norm.replace(curr_col, orig_col, 1)
    print("Reverted COL in series.js")
else:
    print("Warning: curr_col not found in series.js")

with open('series.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(js_norm.replace('\n', '\r\n'))
print("series.js reverted successfully!")

# Revert app.css
with open('app.css', 'r', encoding='utf-8') as f:
    css = f.read()

css_norm = css.replace('\r\n', '\n')

curr_strip = """.squad-mix-wrap {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 13px 15px;
    border-radius: 16px;
    border: 1px solid #1e2b22;
    background: rgba(8, 13, 10, 0.85);
}

.squad-mix-wrap .lbl,
.squad-view-dialog .lbl {
    font-size: 11.5px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted, #98a89d);
    font-weight: 700;
}

.roles,
.squad-view-dialog .roles {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    width: 100%;
}

.ro,
.squad-view-dialog .ro {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 11px;
    background: var(--panel-2, #0f1712);
    border: 1px solid var(--line, #1e2b22);
    font-size: 13px;
    color: #f3f7f1;
    min-width: 0;
    transition: 0.15s;
}

.ro i,
.squad-view-dialog .ro i {
    width: 9px;
    height: 9px;
    border-radius: 3px;
    background: var(--c);
    flex: none;
}

.ro span,
.squad-view-dialog .ro span {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.ro b,
.squad-view-dialog .ro b {
    margin-left: auto;
    font-weight: 700;
}

.ro.warn,
.squad-view-dialog .ro.warn {
    border-color: rgba(255, 184, 77, 0.5);
    color: var(--amber, #ffb84d);
    background: rgba(255, 184, 77, 0.08);
}

.ro.warn b,
.squad-view-dialog .ro.warn b {
    color: #ffb84d;
}"""

orig_strip = """.squad-mix-strip {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 5px;
    width: 100%;
}

.squad-mix-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 3px;
    height: 34px;
    padding: 0 2px;
    border-radius: 999px;
    background: #0f1712;
    border: 1px solid #1e2b22;
    font-size: 11px;
    font-weight: 500;
    color: #d6dfd9;
    white-space: nowrap;
    letter-spacing: -0.015em;
    min-width: 0;
}

.squad-mix-pill b {
    font-weight: 700;
    color: #b4ff2c;
    font-size: 12.5px;
}

.squad-mix-pill.warn {
    border-color: rgba(255, 184, 77, 0.5);
    color: #ffb84d;
    background: rgba(255, 184, 77, 0.08);
}

.squad-mix-pill.warn b {
    color: #ffb84d;
}"""

if curr_strip in css_norm:
    css_norm = css_norm.replace(curr_strip, orig_strip, 1)
    print("Reverted squad-mix-strip styles in app.css")
else:
    print("Warning: curr_strip not found in app.css")

curr_mq = """    .squad-mix-wrap {
        padding: 12px 14px;
    }
    .roles {
        gap: 5px;
    }
    .ro {
        padding: 7px 9px;
        font-size: 12px;
    }"""

orig_mq = """    .squad-mix-strip {
        gap: 4px;
    }
    .squad-mix-pill {
        height: 36px;
        font-size: 11px;
    }
    .squad-mix-pill b {
        font-size: 12px;
    }"""

if curr_mq in css_norm:
    css_norm = css_norm.replace(curr_mq, orig_mq, 1)
    print("Reverted media query in app.css")
else:
    print("Warning: curr_mq not found in app.css")

with open('app.css', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(css_norm.replace('\n', '\r\n'))
print("app.css reverted successfully!")
