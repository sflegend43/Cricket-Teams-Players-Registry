with open('app.py', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if 'def ' in line or '@app.route' in line:
            if 'stat' in line.lower():
                print(f"{idx}: {line.strip()}")
