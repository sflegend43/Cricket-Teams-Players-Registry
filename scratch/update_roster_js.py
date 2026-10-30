with open('roster.js', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. feat-matches/runs/wickets set in setFeaturedPlayer
old_set = """    document.getElementById('feat-matches').textContent = p.matchesPlayed || '0';
    document.getElementById('feat-runs').textContent = p.runsScored || '0';
    document.getElementById('feat-wickets').textContent = p.wicketsTaken || '0';"""
text = text.replace(old_set, "")

# 2. headers
old_headers = "const headers = ['Player ID', 'Name', 'Role', 'Date of Birth', 'Nationality', 'Batting Style', 'Bowling Style', 'Batting Position', 'Matches', 'Runs', 'Wickets', 'Team'];"
new_headers = "const headers = ['Player ID', 'Name', 'Role', 'Date of Birth', 'Nationality', 'Batting Style', 'Bowling Style', 'Batting Position', 'Team'];"
text = text.replace(old_headers, new_headers)

# 3. CSV rows
old_rows = """        p.matchesPlayed || '0',
        p.runsScored || '0',
        p.wicketsTaken || '0',
        p.teamName || currentTeam?.teamName || ''"""
new_rows = """        p.teamName || currentTeam?.teamName || ''"""
text = text.replace(old_rows, new_rows)

with open('roster.js', 'w', encoding='utf-8', newline='') as f:
    f.write(text)
print("Updated remaining roster.js sections")
