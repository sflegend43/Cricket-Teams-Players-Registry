with open('teams.js', 'r', encoding='utf-8') as f:
    c = f.read().replace('\r\n', '\n')

t1 = """    const sortSelect = document.getElementById('teams-sort');
    if (sortSelect) {
        sortSelect.addEventListener('change', (e) => {
            currentSort = e.target.value;
            renderTeams();
        });
    }"""

assert t1 in c, "sortSelect listener not found in teams.js!"
c = c.replace(t1, "", 1)

t2 = """    // Sort teams
    filtered.sort((a, b) => {
        if (currentSort === 'team-asc') return (a.teamName || '').localeCompare(b.teamName || '');
        if (currentSort === 'team-desc') return (b.teamName || '').localeCompare(a.teamName || '');
        if (currentSort === 'country-asc') return (a.country || '').localeCompare(b.country || '');
        if (currentSort === 'coach-asc') return (a.headCoach || '').localeCompare(b.headCoach || '');
        return 0;
    });"""

r2 = """    // Sort teams alphabetically
    filtered.sort((a, b) => (a.teamName || '').localeCompare(b.teamName || ''));"""

assert t2 in c, "sort logic not found in teams.js!"
c = c.replace(t2, r2, 1)

with open('teams.js', 'w', encoding='utf-8', newline='') as f:
    f.write(c.replace('\n', '\r\n'))

print('teams.js updated successfully!')
