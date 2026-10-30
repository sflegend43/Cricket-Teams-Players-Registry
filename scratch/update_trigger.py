import sqlite3
conn = sqlite3.connect('cricket_stats.db')
conn.execute("DROP TRIGGER IF EXISTS trg_squad_player_in_team")
conn.execute('''
    CREATE TRIGGER IF NOT EXISTS trg_squad_player_in_team
    BEFORE INSERT ON SeriesSquadPlayers
    WHEN NOT EXISTS (SELECT 1 FROM Players
                     WHERE playerID = NEW.playerID AND teamName = NEW.teamName COLLATE NOCASE)
    BEGIN SELECT RAISE(ABORT,'player does not belong to this team'); END;
''')
conn.commit()
print("Trigger updated successfully")
conn.close()
