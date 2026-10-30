import re

print("=== MEDIA.PY CONTENT ===")
with open('media.py', 'r', encoding='utf-8') as f:
    print(f.read())

print("\n=== UPLOAD ROUTES IN APP.PY ===")
with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if any(k in line for k in ['/upload', '/avatar', '/flag', '/portrait', '/branding', 'save_media', 'process_image']):
        start = max(0, i - 3)
        end = min(len(lines), i + 25)
        print(f"--- Line {i+1} ---")
        print("".join(lines[start:end]))
        print("="*40)
