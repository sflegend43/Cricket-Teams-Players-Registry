import re

# 1. Revert series.html
with open('series.html', 'r', encoding='utf-8') as f:
    c = f.read()

pattern_html = r'</div>\s*<!--\s*Upgraded Squad Mix\s*-->\s*<div class="squad-mix-wrap">\s*<div class="lbl">Squad mix</div>\s*<div class="roles" id="ss-role-mix-strip" aria-label="Role mix"></div>\s*</div>'
replacement_html = """                        <!-- Role Mix Pills -->
                        <div class="squad-mix-strip" id="ss-role-mix-strip" aria-label="Role mix"></div>
                    </div>"""

new_c, count_html = re.subn(pattern_html, replacement_html, c)
print(f"series.html matches replaced: {count_html}")
with open('series.html', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(new_c)

# 2. Revert series.js
with open('series.js', 'r', encoding='utf-8') as f:
    js = f.read()

pattern_top = r'const ROLE_COLORS\s*=\s*\{[^}]+\};\s*'
js, count_top = re.subn(pattern_top, '', js, count=1)
print(f"series.js top ROLE_COLORS removed: {count_top}")

pattern_mix = r'// Upgraded Role mix grid\s*const mixStrip = document\.getElementById\(\'ss-role-mix-strip\'\);[\s\S]*?mixStrip\.innerHTML = RL\.map\(r => \{[\s\S]*?\}\)\.join\(\'\'\);\s*\}'
replacement_mix = """// Role mix strip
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
js, count_mix = re.subn(pattern_mix, replacement_mix, js)
print(f"series.js mixStrip replaced: {count_mix}")

# Check if COL in openSquadViewModal needs the object definition
pattern_col = r'const COL = ROLE_COLORS;'
replacement_col = """const COL = {
        WicketKeeper: "var(--lime, #b4ff2c)",
        Batsman: "var(--sky, #6fd3ff)",
        AllRounder: "var(--amber, #ffb84d)",
        Bowler: "var(--rose, #ff8fa3)"
    };"""
js, count_col = re.subn(pattern_col, replacement_col, js)
print(f"series.js COL replaced: {count_col}")

with open('series.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(js)

# 3. Revert app.css
with open('app.css', 'r', encoding='utf-8') as f:
    css = f.read()

pattern_css_strip = r'\.squad-mix-wrap\s*\{[\s\S]*?\.ro\.warn b,\s*\.squad-view-dialog \.ro\.warn b\s*\{\s*color:\s*#ffb84d;\s*\}'
replacement_css_strip = """.squad-mix-strip {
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

css, count_css_strip = re.subn(pattern_css_strip, replacement_css_strip, css)
print(f"app.css strip replaced: {count_css_strip}")

pattern_css_mq = r'\.squad-mix-wrap\s*\{\s*padding:\s*12px 14px;\s*\}\s*\.roles\s*\{\s*gap:\s*5px;\s*\}\s*\.ro\s*\{\s*padding:\s*7px 9px;\s*font-size:\s*12px;\s*\}'
replacement_css_mq = """    .squad-mix-strip {
        gap: 4px;
    }
    .squad-mix-pill {
        height: 36px;
        font-size: 11px;
    }
    .squad-mix-pill b {
        font-size: 12px;
    }"""

css, count_css_mq = re.subn(pattern_css_mq, replacement_css_mq, css)
print(f"app.css mq replaced: {count_css_mq}")

with open('app.css', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(css)

print("All files processed!")
