import sqlite3
conn = sqlite3.connect('cricket_stats.db')
try:
    conn.execute("INSERT INTO SeriesSquadPlayers (seriesID, teamName, playerID) VALUES (999, 'Test', 'P1')")
except Exception as e:
    print("Error:", e)
conn.close()
