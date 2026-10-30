with open('players.js', 'r', encoding='utf-8', errors='replace') as f:
    lines = f.readlines()

for i in range(599, min(625, len(lines))):
    print(f"{i+1}: {ascii(lines[i])}")
