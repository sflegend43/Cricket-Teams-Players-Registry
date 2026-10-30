with open('seed_players.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(306, 315):
    print(repr(lines[i]))
