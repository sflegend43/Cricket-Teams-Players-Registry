with open('login.html', 'r', encoding='utf-8') as f:
    text = f.read()
if 'localStorage' in text:
    print('Found in login.html')
with open('auth.js', 'r', encoding='utf-8') as f:
    text = f.read()
for line in text.splitlines():
    if 'localStorage' in line:
        print('auth.js:', line.strip())
