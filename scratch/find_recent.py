import os, time

now = time.time()
recent = []
for root, dirs, files in os.walk('.'):
    if any(x in root for x in ['.git', 'node_modules', '.pytest_cache', '__pycache__']):
        continue
    for f in files:
        p = os.path.join(root, f)
        try:
            mtime = os.path.getmtime(p)
            if now - mtime < 18000: # last 5 hours
                recent.append((mtime, p))
        except:
            pass

recent.sort(reverse=True)
print(f"Total recent files: {len(recent)}")
for mtime, p in recent[:40]:
    tstr = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
    print(f"{tstr} - {p}")
