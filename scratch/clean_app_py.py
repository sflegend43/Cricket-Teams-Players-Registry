with open("app.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

new_lines = []
skip = False
for line in lines:
    # Skip dispatch_pending_squad_requests_for_manager
    if "def dispatch_pending_squad_requests_for_manager(" in line:
        skip = True
    if skip:
        if line.startswith("@app.route('/api/register/manager'"):
            skip = False
        else:
            continue
    
    # Skip notifications block
    if "# Notifications Inbox (Manager)" in line:
        skip = True
    if skip:
        if "# Real-Time SSE Propagation" in line:
            skip = False
        else:
            continue
            
    # Skip notification update in submit_squad
    if "UPDATE notifications SET isRead = 1" in line:
        continue
    if "(actor['id'], series_id))" in line and len(new_lines) > 0 and "# Mark squad_request notification" in new_lines[-1]:
        new_lines.pop()
        continue
    if "# Mark squad_request notification as read if final" in line:
        continue
    if "if final:\n" == line or "if final:\r\n" == line:
        # Check if next line was the notification update
        pass

    # Skip notification in update_series
    if "mgr = conn.execute('''" in line and len(new_lines) > 0 and "INSERT INTO SquadSubmission" in new_lines[-1]:
        skip = True
    if skip and "conn.execute(\"UPDATE Series SET teamsCount" in line:
        skip = False
        new_lines.append(line)
        continue
    if skip:
        continue

    new_lines.append(line)

with open("app.py", "w", encoding="utf-8") as f:
    f.writelines(new_lines)

print("Cleaned app.py lines. Total lines now:", len(new_lines))
