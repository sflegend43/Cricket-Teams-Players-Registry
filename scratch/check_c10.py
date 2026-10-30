with open('teams.html', 'r', encoding='utf-8') as f:
    thtml = f.read()

with open('teams.js', 'r', encoding='utf-8') as f:
    tjs = f.read()

import re
print("=== Filter pills in teams.html ===")
start = thtml.find('team-filter')
if start == -1:
    start = thtml.find('filter')
print(thtml[start:start+400])

print("\n=== Team modal in teams.html ===")
m_start = thtml.find('id="teamModal"')
print(thtml[m_start:m_start+1500])
