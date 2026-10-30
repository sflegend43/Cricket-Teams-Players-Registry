import re

with open('navbar.js', 'r', encoding='utf-8') as f:
    nav_text = f.read()

print("=== NAVBAR.JS HARDCODED STRINGS ===")
for line in nav_text.splitlines():
    if any(k in line for k in ['Pakistan', 'India', 'Australia', 'admin@', '.com', '5001', 'localhost', 'fallback']):
        print(" ", line)

active_js = ['navbar.js', 'auth.js', 'shell.js', 'teams.js', 'roster.js', 'players.js', 'series.js', 'signup.js']
print("\n=== HARDCODED STRINGS IN ACTIVE JS ===")
for js in active_js:
    with open(js, 'r', encoding='utf-8') as f:
        text = f.read()
    for team in ['Pakistan Cricket Team', 'Indian Cricket Team', 'Australian Cricket Team']:
        matches = len(re.findall(re.escape(team), text, re.IGNORECASE))
        if matches:
            print(f"  {js}: '{team}' found {matches} times")
    # Check for localhost/ports
    urls = re.findall(r'http[s]?://[^\s\'"]+', text)
    if urls:
        print(f"  {js}: URLs -> {set(urls)}")
