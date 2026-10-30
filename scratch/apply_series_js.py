with open('series.js', 'r', encoding='utf-8') as f:
    content = f.read()

content_norm = content.replace('\r\n', '\n')

# 1. Define ROLE_COLORS near top
old_top = "    let activeSquadModalData = {"
new_top = """    const ROLE_COLORS = {
        WicketKeeper: "var(--lime, #b4ff2c)",
        Batsman: "var(--sky, #6fd3ff)",
        AllRounder: "var(--amber, #ffb84d)",
        Bowler: "var(--rose, #ff8fa3)"
    };

    let activeSquadModalData = {"""

if old_top in content_norm:
    content_norm = content_norm.replace(old_top, new_top, 1)
    print("Added ROLE_COLORS to top of series.js")
else:
    print("Warning: old_top not found")

# 2. Update role mix rendering in updateSquadSelectorView
old_mix = """        // Role mix strip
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

new_mix = """        // Upgraded Role mix grid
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

if old_mix in content_norm:
    content_norm = content_norm.replace(old_mix, new_mix, 1)
    print("Updated role mix rendering in series.js")
else:
    print("Warning: old_mix not found")

# 3. In openSquadViewModal, make sure COL uses ROLE_COLORS
old_col = """    const COL = {
        WicketKeeper: "var(--lime, #b4ff2c)",
        Batsman: "var(--sky, #6fd3ff)",
        AllRounder: "var(--amber, #ffb84d)",
        Bowler: "var(--rose, #ff8fa3)"
    };"""

new_col = """    const COL = ROLE_COLORS;"""

if old_col in content_norm:
    content_norm = content_norm.replace(old_col, new_col, 1)
    print("Replaced COL in openSquadViewModal")
else:
    print("Notice: old_col not matched, checking if COL already exists")

with open('series.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content_norm.replace('\n', '\r\n'))
print("series.js saved!")
