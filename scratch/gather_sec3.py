import re

print("=== Q23: Password Hashing ===")
with open('rbac.py', 'r', encoding='utf-8') as f:
    rbac_txt = f.read()

m = re.search(r'def hash_password\(.*?\n\n', rbac_txt, re.DOTALL)
if m:
    print(m.group(0))

with open('app.py', 'r', encoding='utf-8') as f:
    app_txt = f.read()

import sqlite3
c = sqlite3.connect('cricket_stats.db')
hashes = c.execute("SELECT password FROM users LIMIT 3").fetchall()
for h in hashes:
    prefix = h[0].split('$')[0] if '$' in h[0] else h[0][:20]
    print("Stored hash prefix pattern:", prefix)

print("\n=== Q24 & Q25: Session creation & token storage ===")
m_sess = re.search(r'def create_session\(.*?\n\n', rbac_txt, re.DOTALL)
if m_sess:
    print(m_sess.group(0))

m_res = re.search(r'def resolve_session\(.*?\n\n', rbac_txt, re.DOTALL)
if m_res:
    print(m_res.group(0))

print("\n=== Q27: Invitation token generation ===")
m_inv = re.search(r'@app\.route\(\'/api/admin/managers/invite\'.*?def invite_manager\(.*?\n(?=@app|\Z)', app_txt, re.DOTALL)
if m_inv:
    print(m_inv.group(0)[:1500])

print("\n=== Q28: Registration validation ===")
m_reg = re.search(r'@app\.route\(\'/api/register\'.*?def register\(.*?\n(?=@app|\Z)', app_txt, re.DOTALL)
if m_reg:
    print(m_reg.group(0))

m_reg_mgr = re.search(r'@app\.route\(\'/api/register/manager\'.*?def register_manager\(.*?\n(?=@app|\Z)', app_txt, re.DOTALL)
if m_reg_mgr:
    print(m_reg_mgr.group(0)[:1500])

print("\n=== Q30: Login endpoint validation & messages ===")
m_log = re.search(r'@app\.route\(\'/api/login\'.*?def login\(.*?\n(?=@app|\Z)', app_txt, re.DOTALL)
if m_log:
    print(m_log.group(0))

print("\n=== Q32: Throttling / Rate limiting ===")
m_thr = re.search(r'def is_throttled\(.*?\n\n', rbac_txt, re.DOTALL)
if m_thr:
    print(m_thr.group(0))
