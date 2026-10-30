import re

pages = [
    'landing.html', 'index.html', 'login.html', 'signup.html', 'register-manager.html',
    'teams.html', 'roster.html', 'players.html', 'series.html', 'admin.html', 'profile.html'
]

for p in pages:
    with open(p, 'r', encoding='utf-8') as f:
        text = f.read()
    title_m = re.search(r'<title>(.*?)</title>', text, re.I | re.DOTALL)
    title = title_m.group(1).strip() if title_m else 'None'
    
    # search for hero / header elements
    h1_m = re.findall(r'<h1[^>]*>(.*?)</h1>', text, re.I | re.DOTALL)
    h2_m = re.findall(r'<h2[^>]*>(.*?)</h2>', text, re.I | re.DOTALL)
    
    # clean tags
    def clean(s):
        return re.sub(r'<[^>]+>', '', s).strip()
    
    print(f"=== {p} ===")
    print(f"  <title>: {title}")
    if h1_m:
        print(f"  <h1>: {[clean(x) for x in h1_m]}")
    if h2_m:
        print(f"  <h2>: {[clean(x) for x in h2_m]}")
