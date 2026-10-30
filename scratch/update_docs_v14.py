import re

doc_files = ['detailed.md', 'complete-detail.md', 'complete-guide.md', 'deatild.md']

for path in doc_files:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Update migration list
        if '- **v13 (Series Status & Format Removal):**' in content and '- **v14 (Decommissioning' not in content:
            target_v13 = "- **v13 (Series Status & Format Removal):** Permanently dropped `status`, `format`, and `season` columns from `Series` to match streamlined tournament architecture."
            v14_entry = target_v13 + "\n- **v14 (Notifications System Retirement):** Permanently dropped `notifications` table and cleaned notification change_log records, replacing offline notifications with live dynamic queries (`/api/manager/squad-requests`)."
            content = content.replace(target_v13, v14_entry)

        # Update ER diagram
        content = content.replace('    users ||--o{ notifications : "receives"\n', '')

        # Remove CREATE TABLE notifications
        notif_ddl = re.compile(r'-- \d+\. Manager Notification Dispatch\r?\nCREATE TABLE notifications \([\s\S]*?\);\r?\n', re.MULTILINE)
        content = notif_ddl.sub('', content)

        # Update Section 21 header and content
        section21_target = "## 21. Notifications, Real-Time Polling & Server-Sent Events\n- `GET /api/notifications`: Retrieves notifications for the logged-in manager.\n- `PUT /api/notifications/<id>/read`: Marks notification as read.\n- `PUT /api/notifications/read-all`: Marks all manager notifications as read.\n- `GET /api/notifications/unread-count`: Returns integer count of unread notifications."
        section21_replacement = "## 21. Real-Time Polling & Server-Sent Events\n- `GET /api/changes`: Polling fallback for real-time change events from `change_log`.\n- `GET /api/events`: Server-Sent Events stream for instantaneous client-side UI sync.\n- `POST /api/events/ticket`: Issues single-use scoped ticket for SSE connection auth.\n- Note: The legacy `/api/notifications` inbox system was decommissioned in Migration 14 in favor of dynamic squad request polling via `/api/manager/squad-requests`."
        content = content.replace(section21_target, section21_replacement)

        # Table of contents update
        content = content.replace("- [21. Notifications, Real-Time Polling & Server-Sent Events](#21-notifications-real-time-polling--server-sent-events)",
                                  "- [21. Real-Time Polling & Server-Sent Events](#21-real-time-polling--server-sent-events)")

        # Matrix update
        content = content.replace("| Receive Targeted Notifications | ❌ | ✅ | ❌ | ❌ |",
                                  "| View Dynamic Squad Requests | ❌ | ✅ | ❌ | ❌ |")

        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated {path}")
    except Exception as e:
        print(f"Error on {path}: {e}")
