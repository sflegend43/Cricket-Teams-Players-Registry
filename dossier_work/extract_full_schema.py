import sqlite3
import json

conn = sqlite3.connect("file:dossier_work/db_copy.sqlite?mode=ro", uri=True)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = cursor.fetchall()

schema_full = {}
for name, sql in tables:
    cursor.execute(f"PRAGMA table_info('{name}')")
    cols = cursor.fetchall()
    
    cursor.execute(f"PRAGMA foreign_key_list('{name}')")
    fks = cursor.fetchall()
    
    cursor.execute(f"PRAGMA index_list('{name}')")
    idxs = cursor.fetchall()
    
    cursor.execute(f"SELECT COUNT(*) FROM '{name}'")
    count = cursor.fetchone()[0]
    
    cursor.execute(f"SELECT * FROM '{name}' LIMIT 3")
    sample = cursor.fetchall()
    
    schema_full[name] = {
        "sql": sql,
        "columns": [{"cid": c[0], "name": c[1], "type": c[2], "notnull": c[3], "dflt": c[4], "pk": c[5]} for c in cols],
        "foreign_keys": [{"id": f[0], "seq": f[1], "table": f[2], "from": f[3], "to": f[4], "on_update": f[5], "on_delete": f[6], "match": f[7]} for f in fks],
        "indexes": [{"seq": i[0], "name": i[1], "unique": i[2], "origin": i[3], "partial": i[4]} for i in idxs],
        "row_count": count,
        "sample": sample
    }

# Also get all triggers
cursor.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger'")
triggers = cursor.fetchall()

# Also get all explicit indexes
cursor.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL")
indexes = cursor.fetchall()

out = {
    "tables": schema_full,
    "triggers": [{"name": t[0], "tbl_name": t[1], "sql": t[2]} for t in triggers],
    "named_indexes": [{"name": i[0], "tbl_name": i[1], "sql": i[2]} for i in indexes]
}

with open("dossier_work/full_schema.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

print("Saved dossier_work/full_schema.json")
