with open('series.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1135, min(1205, len(lines))):
    print(f"{i+1}: {ascii(lines[i])}")
