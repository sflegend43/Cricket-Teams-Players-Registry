import os

keywords = ['invite-team', 'invite-form', 'invite_manager', 'managers/invite']
for f in os.listdir('.'):
    if f.endswith(('.html', '.js', '.py')):
        with open(f, 'r', encoding='utf-8', errors='ignore') as file:
            text = file.read()
            for kw in keywords:
                if kw in text:
                    print(f"{f}: {kw}")
