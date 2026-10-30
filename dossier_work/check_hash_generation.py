import re

files_to_check = ['app.py', 'rbac.py', 'migrations.py', 'seed_data.py', 'seed_players.py']

for fname in files_to_check:
    try:
        with open(fname, 'r', encoding='utf-8') as f:
            text = f.read()
        matches = re.findall(r'generate_password_hash\([^\)]*\)', text)
        if matches:
            print(f"=== {fname} ===")
            for m in matches:
                print(" ", m)
    except Exception as e:
        print(f"{fname}: {e}")
