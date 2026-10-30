with open('players.js', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. statsRow
old_stats_row = """function statsRow(p) {

    const m = p.matchesPlayed || 0, r = p.runsScored || 0, w = p.wicketsTaken || 0;

    if (!m && !r && !w) return '';

    return '<div class="pc-stats">' +

        '<div><div class="pc-stat-v">' + m + '</div><div class="pc-stat-l">Matches</div></div>' +

        '<div><div class="pc-stat-v">' + r + '</div><div class="pc-stat-l">Runs</div></div>' +

        '<div><div class="pc-stat-v">' + w + '</div><div class="pc-stat-l">Wickets</div></div>' +

        '</div>';

}"""

new_stats_row = """function statsRow(p) {
    return '';
}"""

if old_stats_row in text:
    text = text.replace(old_stats_row, new_stats_row)
    print("Replaced statsRow")
else:
    print("old_stats_row not found exactly, will use regex")

# 2. statsMeta
old_stats_meta = """    let statsMeta = '';

    if (p.matchesPlayed || p.runsScored || p.wicketsTaken) {

        statsMeta = '<span class="who-stat">' + (p.matchesPlayed || 0) + 'M · ' + (p.runsScored || 0) + 'R · ' + (p.wicketsTaken || 0) + 'W</span>';

    }"""

if old_stats_meta in text:
    text = text.replace(old_stats_meta, "    let statsMeta = '';")
    print("Replaced statsMeta")
else:
    print("old_stats_meta not found exactly")

old_who_type = "'<div class=\"who-type\"><span class=\"kind-dot\"></span>National Team' + (statsMeta ? ' &bull; ' + statsMeta : '') + '</div>' +"
new_who_type = "'<div class=\"who-type\"><span class=\"kind-dot\"></span>National Team</div>' +"
if old_who_type in text:
    text = text.replace(old_who_type, new_who_type)
    print("Replaced who-type")
else:
    print("old_who_type not found")

# 3. openEditModal
old_edit_open = """    document.getElementById('edit-matches').value = p.matchesPlayed || 0;

    document.getElementById('edit-runs').value    = p.runsScored || 0;

    document.getElementById('edit-wickets').value = p.wicketsTaken || 0;

    // Only the team manager endpoint saves these numbers.

    document.getElementById('edit-stats').hidden  = !isManager();"""

if old_edit_open in text:
    text = text.replace(old_edit_open, "")
    print("Replaced edit-open")
else:
    print("old_edit_open not found")

# 4. submitEdit
old_edit_submit = """    if (isManager()) {

        body.matchesPlayed = parseInt(document.getElementById('edit-matches').value, 10) || 0;

        body.runsScored    = parseInt(document.getElementById('edit-runs').value, 10) || 0;

        body.wicketsTaken  = parseInt(document.getElementById('edit-wickets').value, 10) || 0;

    }"""

if old_edit_submit in text:
    text = text.replace(old_edit_submit, "")
    print("Replaced edit-submit")
else:
    print("old_edit_submit not found")

with open('players.js', 'w', encoding='utf-8', newline='') as f:
    f.write(text)
