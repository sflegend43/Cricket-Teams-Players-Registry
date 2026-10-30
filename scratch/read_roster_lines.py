with open('roster.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("--- 345-365 ---")
for i in range(344, min(365, len(lines))):
    print(f"{i+1}: {ascii(lines[i])}")

print("--- 435-460 ---")
for i in range(434, min(460, len(lines))):
    print(f"{i+1}: {ascii(lines[i])}")
