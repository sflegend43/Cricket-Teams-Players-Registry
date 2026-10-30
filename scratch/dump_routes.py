import re

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

routes = []
i = 0
while i < len(lines):
    line = lines[i]
    if line.strip().startswith('@app.route('):
        start_line = i + 1
        m_route = re.search(r"@app\.route\('([^']+)'(?:,\s*methods=\[([^\]]+)\])?\)", line)
        if not m_route:
            # maybe multiline or double quotes
            chunk = "".join(lines[i:i+4])
            m_route = re.search(r'@app\.route\(["\']([^"\']+)["\'](?:,\s*methods=\[([^\]]+)\])?\)', chunk)
        
        path = m_route.group(1) if m_route else "UNKNOWN"
        methods_raw = m_route.group(2) if m_route and m_route.group(2) else "'GET'"
        methods = [m.strip(" '\"") for m in methods_raw.split(',')]
        
        # Look ahead for @access and def
        auth = "None"
        roles = []
        func_name = "UNKNOWN"
        for j in range(i+1, min(len(lines), i+10)):
            l_sub = lines[j].strip()
            if l_sub.startswith('@access('):
                auth = l_sub
                if 'public=True' in l_sub:
                    roles = ['Public']
                else:
                    roles = re.findall(r"['\"]([^'\"]+)['\"]", l_sub)
            elif l_sub.startswith('def '):
                func_name = re.search(r'def\s+([a-zA-Z0-9_]+)', l_sub).group(1)
                break
        routes.append({
            'line': start_line,
            'path': path,
            'methods': ", ".join(methods),
            'func': func_name,
            'auth': auth,
            'roles': ", ".join(roles) if roles else "Public/None"
        })
    i += 1

print(f"Total routes found: {len(routes)}")
for r in routes:
    print(f"| {r['line']} | `{r['methods']}` | `{r['path']}` | `{r['func']}` | `{r['roles']}` |")
