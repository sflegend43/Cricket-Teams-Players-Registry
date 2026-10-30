with open('series.html', 'r', encoding='utf-8') as f:
    c = f.read().replace('\r\n', '\n')

# 1. Update Subnav & Toolbar on series.html
t1 = """        <!-- Status Filter Tabs + Toolbar -->
        <section aria-label="Filter series" style="display:grid;gap:16px">
            <div class="tabs" id="tabs" role="group" aria-label="Status">
                <!-- Status tabs injected dynamically with live counts -->
            </div>
            <div class="bar">
                <label class="box search">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>
                    <input id="q" type="search" placeholder="Search by series name, team or season…" autocomplete="off" aria-label="Search series">
                </label>
                <div class="box sel">
                    <svg class="l" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M5.6 18.4 18.4 5.6M8.5 20.2 20.2 8.5"/></svg>
                    <select id="fmt" aria-label="Format">
                        <option value="">All Formats</option>
                        <option value="T20">T20</option>
                        <option value="ODI">ODI</option>
                        <option value="T10">T10</option>
                        <option value="Test">TEST</option>
                    </select>
                    <svg class="r" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
                </div>
                <div class="box sel">
                    <svg class="l" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h16M4 12h10M4 18h5M17 14v6m0 0-2.5-2.5M17 20l2.5-2.5"/></svg>
                    <select id="sort" aria-label="Sort">
                        <option value="new">Newest First</option>
                        <option value="old">Oldest First</option>
                        <option value="az">Name A – Z</option>
                    </select>
                    <svg class="r" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
                </div>
            </div>
        </section>"""

r1 = """        <!-- Search Toolbar -->
        <section aria-label="Search series">
            <div class="bar">
                <label class="box search">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>
                    <input id="q" type="search" placeholder="Search by series or team name…" autocomplete="off" aria-label="Search series">
                </label>
            </div>
        </section>"""

assert t1 in c, "t1 toolbar not found in series.html!"
c = c.replace(t1, r1, 1)

# 2. Update Series Form Modal fields
# Remove sf-format, sf-status, sf-season-fld
t2_start = '                            <div class="series-fld">\n                                <div class="series-fld-head">\n                                    <span class="series-fld-ic" aria-hidden="true">\n                                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">\n                                            <circle cx="12" cy="12" r="9"/>\n                                            <path d="M5.6 18.4 18.4 5.6M8.5 20.2 20.2 8.5"/>\n                                        </svg>\n                                    </span>\n                                    <label class="series-fld-lbl" for="sf-format">Match Format <span class="required">*</span></label>'
t2_end = '                        <!-- Right Column: Dedicated Participating Teams Selection Panel -->'

idx_fld_start = c.find(t2_start)
idx_fld_end = c.find(t2_end)
assert idx_fld_start != -1 and idx_fld_end != -1, "t2 fields not found in series.html!"
c = c[:idx_fld_start] + "                        </div>\n\n" + c[idx_fld_end:]

# 3. Update squadViewModal in series.html
t3 = """            <aside class="side">
                <span class="st" id="sv-series-status-tag"><i></i><span id="sv-status-txt">Upcoming</span></span>
                <h1 id="sv-title"><span id="sv-series-name">Tournament</span><span class="squad-sub">Squads</span></h1>
                <div class="meta" id="sv-series-meta">
                    <span class="tag" id="sv-format-tag">Test format</span>
                    <span class="tag" id="sv-type-tag">Bilateral</span>
                    <span class="tag" id="sv-season-tag">Season 2026/27</span>
                </div>"""

r3 = """            <aside class="side">
                <h1 id="sv-title"><span id="sv-series-name">Tournament</span><span class="squad-sub">Squads</span></h1>
                <div class="meta" id="sv-series-meta">
                    <span class="tag" id="sv-type-tag">Tournament</span>
                </div>"""

assert t3 in c, "t3 squadViewModal not found in series.html!"
c = c.replace(t3, r3, 1)

with open('series.html', 'w', encoding='utf-8', newline='') as f:
    f.write(c.replace('\n', '\r\n'))

print('series.html updated successfully!')
