with open('login.html', 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f, 1):
        if 'input' in l or 'button' in l or 'form' in l or 'id=' in l:
            print(f"{idx}: {l.strip()[:80]}")
