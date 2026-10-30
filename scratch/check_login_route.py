with open('app.py', 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f, 1):
        if 'def login' in l or '@app.route(\'/api/login' in l or '@app.route(\'/api/auth/login' in l:
            print(f"{idx}: {l.strip()}")
