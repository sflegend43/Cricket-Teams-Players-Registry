with open('teams.js', 'r', encoding='utf-8') as f:
    t_text = f.read()
idx = t_text.find('function openDeleteModal(')
print("=== teams.js openDeleteModal ===")
print(t_text[idx:idx+800])

with open('players.js', 'r', encoding='utf-8') as f:
    p_text = f.read()
idx2 = p_text.find('function openDeleteModal(')
print("=== players.js openDeleteModal ===")
print(p_text[idx2:idx2+800])
