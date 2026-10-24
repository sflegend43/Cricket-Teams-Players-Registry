# Patch teams.js
with open('teams.js', 'r', encoding='utf-8') as f:
    t_content = f.read()

t_old = "function isAdmin() { return getUser()?.role === 'Admin'; }"
t_new = "function isAdmin() { const r = (getUser()?.role || '').toLowerCase(); return r === 'admin'; }"
if t_old in t_content:
    t_content = t_content.replace(t_old, t_new)
    with open('teams.js', 'w', encoding='utf-8') as f:
        f.write(t_content)
    print("teams.js patched successfully.")
else:
    print("teams.js already patched or pattern not found.")

# Patch roster.js
with open('roster.js', 'r', encoding='utf-8') as f:
    r_content = f.read()

r_old = "function isAdmin() { return getUser()?.role === 'Admin'; }"
r_new = "function isAdmin() { const r = (getUser()?.role || '').toLowerCase(); return r === 'admin'; }"
if r_old in r_content:
    r_content = r_content.replace(r_old, r_new)
    with open('roster.js', 'w', encoding='utf-8') as f:
        f.write(r_content)
    print("roster.js patched successfully.")
else:
    print("roster.js already patched or pattern not found.")

# Patch series.js line 367
with open('series.js', 'r', encoding='utf-8') as f:
    s_content = f.read()

s_old = """        const user = getUser();
        const isAdmin = user && user.role === 'Admin';
        const isManager = user && user.role === 'TeamManager';"""

s_new = """        const user = getUser();
        const role = (user && user.role ? user.role.toLowerCase() : 'fan');
        const isAdmin = role === 'admin';
        const isManager = role === 'manager' || role === 'teammanager';"""

if s_old in s_content:
    s_content = s_content.replace(s_old, s_new)
    with open('series.js', 'w', encoding='utf-8') as f:
        f.write(s_content)
    print("series.js patched successfully.")
else:
    print("series.js already patched or pattern not found.")
