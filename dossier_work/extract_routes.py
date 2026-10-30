import re
import json

routes = []
with open("app.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

current_decorators = []
for i, line in enumerate(lines, 1):
    stripped = line.strip()
    if stripped.startswith("@"):
        current_decorators.append((i, stripped))
    elif stripped.startswith("def "):
        func_match = re.match(r"def\s+([a-zA-Z0-9_]+)\s*\((.*?)\):", stripped)
        if func_match and current_decorators:
            func_name = func_match.group(1)
            params = func_match.group(2)
            
            # Check if any decorator is an app.route
            app_routes = [d for d in current_decorators if "@app.route" in d[1] or "@app.get" in d[1] or "@app.post" in d[1]]
            if app_routes:
                access_decs = [d for d in current_decorators if "@access" in d[1]]
                for dec_line, dec_str in app_routes:
                    # extract path and methods
                    route_match = re.search(r"@app\.route\(\s*[\"']([^\"']+)[\"'](?:\s*,\s*methods\s*=\s*(\[[^\]]+\]))?", dec_str)
                    if route_match:
                        path = route_match.group(1)
                        methods_str = route_match.group(2)
                        methods = eval(methods_str) if methods_str else ["GET"]
                    else:
                        path = dec_str
                        methods = ["GET"]
                    
                    role_req = "public/none"
                    if access_decs:
                        role_match = re.search(r"@access\((.*?)\)", access_decs[0][1])
                        role_req = role_match.group(1) if role_match else "authenticated"
                    
                    routes.append({
                        "line": dec_line,
                        "def_line": i,
                        "path": path,
                        "methods": methods,
                        "function": func_name,
                        "params": params,
                        "access": role_req,
                        "decorators": [d[1] for d in current_decorators]
                    })
        current_decorators = []
    elif not stripped.startswith("#") and stripped != "":
        current_decorators = []

with open("dossier_work/routes_extracted.json", "w", encoding="utf-8") as f:
    json.dump(routes, f, indent=2)

print(f"Total routes found: {len(routes)}")
page_routes = [r for r in routes if not r["path"].startswith("/api/")]
api_routes = [r for r in routes if r["path"].startswith("/api/")]
print(f"Page / static routes: {len(page_routes)}")
print(f"API routes: {len(api_routes)}")
