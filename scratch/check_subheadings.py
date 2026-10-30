import re, sys
sys.stdout.reconfigure(encoding='utf-8')

pages = [
    'landing.html', 'index.html', 'login.html', 'signup.html', 'register-manager.html',
    'teams.html', 'roster.html', 'players.html', 'series.html', 'admin.html', 'profile.html'
]

for p in pages:
    with open(p, 'r', encoding='utf-8') as f:
        text = f.read()
    print(f"\n==================== {p} ====================")
    title_m = re.search(r'<title>(.*?)</title>', text, re.I | re.DOTALL)
    print("Page Title:", title_m.group(1).strip() if title_m else '')
    
    # look for h1 + sibling p or sub
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>\s*(?:<p[^>]*>(.*?)</p>)?', text, re.I | re.DOTALL)
    if h1:
        print("H1:", re.sub(r'<[^>]+>', '', h1.group(1)).strip())
        if h1.group(2):
            print("Sub:", re.sub(r'<[^>]+>', '', h1.group(2)).strip())
    else:
        print("No H1 found")
