with open('auth.js', 'r', encoding='utf-8') as f:
    text = f.read()

for l in text.splitlines():
    if 'function authHeaders' in l or 'getToken' in l or 'token' in l.lower():
        print(l[:100])
