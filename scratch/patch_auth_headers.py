# Patch authHeaders in teams.js
with open('teams.js', 'r', encoding='utf-8') as f:
    t_content = f.read()

t_old = """function authHeaders() {
    const u = getUser();
    return { 'Content-Type': 'application/json', ...(u?.token ? { Authorization: 'Bearer ' + u.token } : {}) };
}"""

t_new = """function authHeaders() {
    const u = getUser();
    const token = (u && u.token) || localStorage.getItem('cricketToken') || '';
    return { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) };
}"""

if t_old in t_content:
    t_content = t_content.replace(t_old, t_new)
    with open('teams.js', 'w', encoding='utf-8') as f:
        f.write(t_content)
    print("teams.js authHeaders patched.")

# Patch authHeaders in roster.js
with open('roster.js', 'r', encoding='utf-8') as f:
    r_content = f.read()

if t_old in r_content:
    r_content = r_content.replace(t_old, t_new)
    with open('roster.js', 'w', encoding='utf-8') as f:
        f.write(r_content)
    print("roster.js authHeaders patched.")
