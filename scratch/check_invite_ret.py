with open('app.py', 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f, 1):
        if 'def invite_manager' in l:
            print(f"{idx}: {l.strip()}")
