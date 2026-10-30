import glob, re
from bs4 import BeautifulSoup

pages = [
    'landing.html', 'index.html', 'teams.html', 'players.html',
    'roster.html', 'series.html', 'admin.html', 'profile.html',
    'login.html', 'signup.html', 'register-manager.html'
]

for p in pages:
    with open(p, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    title = soup.title.string.strip() if soup.title and soup.title.string else 'None'
    h1 = soup.find('h1')
    h1_text = h1.get_text(strip=True) if h1 else 'None'
    h2s = [h2.get_text(strip=True) for h2 in soup.find_all('h2')[:3]]
    sub = soup.find(class_=re.compile(r'sub|lead|desc'))
    sub_text = sub.get_text(strip=True) if sub else 'None'
    print(f"Page: {p}")
    print(f"  Title: {title}")
    print(f"  H1: {h1_text}")
    print(f"  Sub/H2s: {sub_text} | H2s: {h2s}")
