with open('series.js', 'r', encoding='utf-8', errors='replace') as f:
    lines = f.readlines()

print("--- 1250 to 1270 ---")
for i in range(1249, min(1270, len(lines))):
    print(f"{i+1}: {ascii(lines[i])}")

print("--- 1430 to 1485 ---")
for i in range(1429, min(1485, len(lines))):
    print(f"{i+1}: {ascii(lines[i])}")
