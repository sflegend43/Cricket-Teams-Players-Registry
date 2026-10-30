with open('tests/test_rbac_constraints.py', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f, 1):
        if 'api/players' in line:
            print(f"{idx}: {line.strip()[:100]}")
