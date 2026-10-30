import os

user_dir = r"C:\Users\E-TIME"
matches = []

for root, dirs, files in os.walk(user_dir):
    # skip deep or hidden noisy dirs
    if any(k in root for k in ['AppData', '.gemini', 'node_modules', '.git', '.cache', 'pw-tmp']):
        continue
    for d in dirs:
        if 'verif' in d.lower():
            matches.append(os.path.join(root, d))
    for f in files:
        if 'verif' in f.lower() or 'question' in f.lower():
            matches.append(os.path.join(root, f))

print("Matches found around C:\\Users\\E-TIME:")
for m in matches:
    print(m)
