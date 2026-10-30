with open('teams.html', 'r', encoding='utf-8') as f:
    c = f.read().replace('\r\n', '\n')

t = """        <!-- Search & Filter Toolbar -->
        <section class="teams-toolbar" aria-label="Search and sort teams">
            <div class="search-box">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
                <input type="search" id="teams-search" placeholder="Search by team, country or coach…" autocomplete="off" aria-label="Search teams">
            </div>
            <div class="sort-box">
                <svg class="sort-icon-left" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16M4 12h10M4 18h6"/></svg>
                <select id="teams-sort" aria-label="Sort teams">
                    <option value="team-asc">Sort by: Team A – Z</option>
                    <option value="team-desc">Sort by: Team Z – A</option>
                    <option value="country-asc">Sort by: Country</option>
                    <option value="coach-asc">Sort by: Head Coach</option>
                </select>
                <svg class="sort-icon-right" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>
            </div>
        </section>"""

r = """        <!-- Search & Filter Toolbar -->
        <section class="teams-toolbar" aria-label="Search teams">
            <div class="search-box">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
                <input type="search" id="teams-search" placeholder="Search by team, country or coach…" autocomplete="off" aria-label="Search teams">
            </div>
        </section>"""

assert t in c, "teams-sort not found in teams.html!"
c = c.replace(t, r, 1)

with open('teams.html', 'w', encoding='utf-8', newline='') as f:
    f.write(c.replace('\n', '\r\n'))

print('teams.html updated successfully!')
