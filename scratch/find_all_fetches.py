with open('admin.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx, line in enumerate(lines, 1):
    if 'fetch(' in line:
        # print next 3 lines
        snippet = "".join(lines[idx-1:idx+3]).replace('\n', ' ')
        print(f"{idx}: {snippet[:120]}")
