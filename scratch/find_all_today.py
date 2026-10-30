import os, time

user_home = r"C:\Users\E-TIME"
today = time.time() - 86400

results = []
for root, dirs, files in os.walk(user_home):
    # skip node_modules, git, cache, temp, appdata/local/temp
    if any(k in root.lower() for k in ['node_modules', '.git', '.cache', 'appdata', 'pw-tmp', 'site-packages']):
        continue
    for f in files:
        full = os.path.join(root, f)
        try:
            mtime = os.path.getmtime(full)
            if mtime > today:
                results.append((mtime, full))
        except:
            pass

results.sort(reverse=True)
print(f"Total files from today in C:\\Users\\E-TIME (excluding node_modules/git/appdata): {len(results)}")
for mtime, p in results[:50]:
    tstr = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
    print(f"{tstr} - {p}")
