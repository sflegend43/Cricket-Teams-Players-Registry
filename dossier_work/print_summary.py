import json

with open('dossier_work/db_analysis.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

print('=== PRAGMAS & INTEGRITY ===')
print('PRAGMA user_version:', d['user_version'])
print('PRAGMA foreign_keys:', d['foreign_keys'])
print('PRAGMA integrity_check:', d['integrity_check'])
print(f'Total application tables: {len(d["tables"])}')

print('\n=== TABLES & ROW COUNTS ===')
for t in d['tables']:
    print(f'  {t:20s}: {d["table_details"][t]["row_count"]:5d} rows')

print('\n=== SCHEMA_VERSION ROWS ===')
for r in d.get('schema_version_rows', []):
    print(' ', r)

print('\n=== PASSWORD HASH DISTRIBUTION ===')
print(' ', d.get('password_hash_distribution'))

print('\n=== TRIGGERS ===')
for m in d['sqlite_master']:
    if m['type'] == 'trigger':
        print(f'  Trigger: {m["name"]} on {m["tbl_name"]}')
        print(f'    SQL: {m["sql"]}')

print('\n=== INDEXES ===')
for m in d['sqlite_master']:
    if m['type'] == 'index':
        print(f'  Index: {m["name"]} on {m["tbl_name"]} (sql: {m["sql"]})')

print('\n=== ENUMS / DISTINCT VALUES ===')
for k, v in d.get('enums', {}).items():
    print(f'  {k}: {v}')

print('\n=== TEAMS ===')
for tm in d.get('teams', []):
    print(' ', tm)

print('\n=== SQUADS ROWS ===')
for sq in d.get('squads_rows', []):
    print(' ', sq)

print(f'\nTotal series: {d.get("total_series")}, Test series: {d.get("test_series_count")}')
print(f'Total users: {d.get("total_users")}')
