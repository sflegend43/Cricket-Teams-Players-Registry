with open('players.js', 'r', encoding='utf-8') as f:
    content = f.read()

old_block = """function authHeaders() {
    const u = getUser();
    return { 'Content-Type': 'application/json', ...(u?.token ? { Authorization: 'Bearer ' + u.token } : {}) };
}

function flagUrl(nat) {
    const code = COUNTRY_CODE[(nat || '').toLowerCase()];
    return code ? 'https://flagcdn.com/24x18/' + code + '.png' : '';
}
function flagImg(nat, cls) {
    const url = flagUrl(nat);
    return url ? '<img ' + (cls ? 'class="' + cls + '" ' : '') + 'src="' + url + '" alt="" width="20" height="15" onerror="this.remove()">' : '';
}

function isAdmin() { return getUser()?.role === 'Admin'; }
function isManager() { const r = getUser()?.role; return r === 'TeamManager' || r === 'Manager'; }
function canEdit(p) {
    if (isAdmin()) return true;
    const u = getUser();
    return isManager() && !!u.managedTeam && u.managedTeam === p.teamName;
}"""

new_block = """function authHeaders() {
    const u = getUser();
    const token = (u && u.token) || localStorage.getItem('cricketToken') || '';
    return { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) };
}

function flagUrl(nat) {
    const code = COUNTRY_CODE[(nat || '').toLowerCase()];
    return code ? 'https://flagcdn.com/24x18/' + code + '.png' : '';
}
function flagImg(nat, cls) {
    const url = flagUrl(nat);
    return url ? '<img ' + (cls ? 'class="' + cls + '" ' : '') + 'src="' + url + '" alt="" width="20" height="15" onerror="this.remove()">' : '';
}

function isAdmin() { const r = (getUser()?.role || '').toLowerCase(); return r === 'admin'; }
function isManager() { const r = (getUser()?.role || '').toLowerCase(); return r === 'manager' || r === 'teammanager'; }
function canEdit(p) {
    if (p && p.canEdit !== undefined) return p.canEdit;
    if (isAdmin()) return true;
    const u = getUser();
    const team = u ? (u.teamName || u.managedTeam || '') : '';
    return isManager() && !!team && team.toLowerCase() === (p.teamName || '').toLowerCase();
}"""

# Normalise line endings for search and replace
content_norm = content.replace('\r\n', '\n')
if old_block in content_norm:
    content_norm = content_norm.replace(old_block, new_block)
    with open('players.js', 'w', encoding='utf-8') as f:
        f.write(content_norm.replace('\n', '\r\n'))
    print("Successfully replaced block in players.js")
else:
    print("Block not found in players.js")
