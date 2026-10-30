with open('profile.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in profile.html: {len(lines)}")
for i, line in enumerate(lines):
    if '/api/me' in line or 'fetch(' in line or '<script' in line:
        print(f"profile.html:{i+1}: {line.strip()[:100]}")
