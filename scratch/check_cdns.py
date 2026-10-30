import glob, re

patterns = [r'https?://[^\s\"\'<>]+']
found = set()
for ext in ['*.html', '*.js', '*.css']:
    for f in glob.glob(ext):
        content = open(f, encoding='utf-8').read()
        for p in patterns:
            for m in re.findall(p, content):
                if not any(k in m for k in ['w3.org', 'schema.org', '127.0.0.1', 'localhost', 'github.com']):
                    found.add((f, m))

if found:
    for f, u in sorted(found):
        print(f, '->', u)
else:
    print('NO external CDNs, fonts, or APIs found! Completely local and self-contained.')
