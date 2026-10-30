# VERIFIED FACT SHEET: Cricket Team & Player Registry System
Source: ANSWERS.md (Anti Gravity, 26 Oct 2026), cross-checked by Claude against the two planning documents and against ANSWERS.md itself.

**Confidence tags:** `[OK]` = consistent, backed by a DB dump / code excerpt / test run. `[CHECK]` = contradicts another answer; do not put in the report until follow-up round 2 settles it.

---

## 0. Corrections to my own earlier errata (I got three wrong)
| Earlier item | What I said | What the code shows |
|---|---|---|
| A1 table count | 16 tables (13 core + 3 supporting) | **15 application tables** (+ `sqlite_sequence`). `notifications` was dropped in migration v14. |
| A3 session token | 64-char hex via `token_hex(32)` | Real: `secrets.token_urlsafe(32)` (43-char URL-safe string). Your docs were wrong; so was my correction. |
| A10 team deletion | Blocked by FKs on `users`/`invitations` | Real: `invitations.teamName` is `ON DELETE CASCADE`, and `delete_team()` first deletes the team's invitations and sets managers' `teamName` to NULL, so deletion succeeds. |

All other items (A2, A4–A9, A11, A12) are **confirmed**.

---

## 1. Project facts `[OK]`
- **Stack:** Python 3.14.2, Flask 3.1.2, Werkzeug 3.1.4, SQLite 3.50.4, Pillow 13.0.0, pytest 9.1.1, Playwright 1.64.1 (Node, uses local Chrome). `requirements.txt`: flask>=3.0,<4.0; werkzeug>=3.0,<4.0; pillow>=10.0; pytest>=8.0.
- **Not Jinja2.** No `render_template`, no `templates/` folder. Flask serves static `.html` files with `send_from_directory`; pages fetch JSON with vanilla JavaScript.
- **Run:** `python app.py` → `app.run(port=5001, debug=True)` (host defaults to 127.0.0.1, debug mode ON). `Start_App.bat` opens `http://localhost:5001/index.html` and restarts the server in a loop if it crashes.
- **Modules:** `app.py` (1,532 lines, 70 routes: 18 page/static + 52 `/api/`), `rbac.py` (308), `migrations.py` (390, schema v14), `media.py` (90, image pipeline: Pillow validation, EXIF strip, resize, UUID filenames).
- **Frontend:** 11 HTML pages, 14 JS files (`series.js` 6,624 lines), 4 CSS files (`app.css` 24,389 lines). No external JS libraries. External resources: Google Fonts (Inter; Cabinet Grotesk on admin/profile/register-manager) and FlagCDN as a fallback flag image.
- **Uploads:** max 3 MB; png/jpg/jpeg/webp only (SVG rejected); validated in browser (`accept`) and backend (`media.py`); stored under `images/uploads/{avatars,players,flags,branding}/` with random UUID names.
- **Seed/real data:** 250 players, 10 real teams (+1 test artifact, see C3).

## 2. Database `[OK]` (schema version 14, WAL, foreign keys ON)
**15 tables:** `Players`(250 rows), `Series`(121), `SeriesSquadPlayers`(463), `SeriesTeams`(216), `Squad`(10), `SquadSubmission`(216), `Team`(11), `app_settings`(2), `audit_log`(1,656), `change_log`(922), `contact_messages`(0), `invitations`(0), `schema_version`(14), `sessions`(3), `users`(4).
- **Team:** teamName PK, country, headCoach, managerName, teamType (default 'National'), teamLogo, countryLogo, flagPath. **No captain, no win/loss.**
- **Players:** playerID PK, playerName, playerDOB, playerNationality, playerRole, teamName (FK, ON DELETE SET NULL), playerPic, battingStyle, bowlingStyle, battingOrder (default 'Middle Order'), battingPosition, portraitPath. **No runs/wickets/averages/ICC ranking anywhere.**
- **Series:** seriesID, seriesName, seriesType ('Bilateral' or 'Tournament'), teamsCount. No dates/status/format.
- **users:** id, fullname, email (UNIQUE NOCASE), password, role CHECK(fan|manager|admin), teamName FK, status CHECK(active|revoked), avatarPath, created, lastLogin, createdBy. *No CHECK tying manager to a team* (my documents' DDL had one; real DDL does not).
- **sessions:** id, tokenHash UNIQUE, userID (CASCADE), created, expiresAt, userAgent, lastSeen.
- **invitations:** id, teamName (CASCADE), email, tokenHash UNIQUE, createdBy, createdAt, expiresAt, usedAt, usedBy, revokedAt.
- **SquadSubmission:** (seriesID, teamName) PK, status CHECK(pending|draft|final), submittedBy, updated, finalizedAt.
- **SeriesSquadPlayers:** id, seriesID, teamName, playerID, isCaptain, isViceCaptain (**both unused by any UI**), UNIQUE(seriesID, teamName, playerID).
- **Other:** SeriesTeams, Squad (**dormant legacy table**, only read by unused `GET /api/squads`), change_log, audit_log (no FK on userID), contact_messages, app_settings (site name/logo), schema_version.
- **Triggers:** `trg_squad_player_in_team` (aborts "player does not belong to this team"), `trg_squad_not_locked` (aborts "squad is final and locked"). **Indexes:** `uq_one_active_manager_per_team`, `uq_one_open_invite_per_team`, `ix_sessions_user`, `ix_change_log_seq`, `ix_audit_log_created`.
- **Migrations v1–v14:** users RBAC → sessions → invitations → app_settings → media paths → SquadSubmission → notifications → change_log → audit_log → status normalisation → triggers/indexes → drop player counters → drop Series status/format/season → drop notifications.
- **Delete behaviour:** team delete → players become free agents (teamName NULL), series links/submissions/squad rows cascade, invitations removed, manager's teamName set NULL. Player delete → blocked (409 "Player is locked in a finalized squad") if in any final squad, else removed. Series delete → cascades to teams, submissions, squad rows.
- **Real teams:** Afghanistan, Australian, Bangladesh, England, Indian, New Zealand, Pakistan, South Africa, Sri Lanka, West Indies Cricket Teams (24–28 players each). Roles stored: Bowler 95, AllRounder 68, Batsman 58, **WicketKeeper 29** (exact string `WicketKeeper`).
- **Accounts present:** admin@cricket.com (admin); manager@pakistan.com (Pakistan manager); manager@india.com (India manager); mgr@sa.com (test). **No fan account exists in the DB.**

## 3. Authentication & security `[OK]`
- Passwords: Werkzeug hashes; new passwords use `pbkdf2:sha256` (seed users show `scrypt`; see C7). Length 8–128 enforced by the backend (login too).
- Session: raw token `secrets.token_urlsafe(32)` is returned once; DB stores only its SHA-256 (`tokenHash`). Client keeps `cricketToken` and `cricketUser` in `localStorage`, sends `Authorization: Bearer <token>`. Lifetime 7 days, sliding (renewed when `lastSeen` is over 1 hour old); expired sessions are deleted and return 401 "Session expired".
- Logout: server deletes the session row; client clears localStorage; **every role is sent to `login.html`** (not the landing page).
- Login redirect: **all roles go to `index.html`** (the dashboard); the navbar shows role-specific buttons (Admin → "Console", Manager → "My Team").
- Invitation: `token_urlsafe(32)`, only SHA-256 stored, **expires in 3 days**, single use (atomic UPDATE), revocable, expired invitations auto-revoked when a new one is generated for the team. Registration takes the email from the invitation (client cannot change it).
- Rate limits (in memory): login 6/min per IP+email; register 5/min per IP; contact 3 per 5 min per IP.
- No CSRF token (Bearer header instead), no CORS, **no security headers, no HTTPS, no password reset, no email sending**.
- SQL is fully parameterised (two f-string builders use only allow-listed column names).
- `/api/seed` and `/api/dev/reset`: admin only.
- **Exact messages:** login failure `Invalid credentials` (UI shows `Incorrect email or password.`); revoked `Account has been revoked. Contact administrator.`; 429 `Too many failed login attempts. Please wait a minute.`; duplicate email `That email already belongs to an existing account`; short password `Password must be 8 to 128 characters`; bad token `Invalid or expired invitation token`; used token `This invitation has already been used`; invite conflicts `Team "X" already has an active manager` / `already has an open invitation` (409); series needs `A series requires at least 2 distinct participating teams`; submit `A minimum of 11 players is required to finalize the squad`.

## 4. Roles & permissions `[OK]` except guest access (C1)
- **Admin:** invitations, manager revoke/reinstate/delete, branding, team CRUD + flag, series CRUD, reassign player, seed/reset; also player CRUD.
- **Manager:** own-team player create/edit/delete/portrait (cannot change teamName/nationality), own-team squad draft/submit, `GET /api/manager/squad-requests`. Cannot touch teams/series/admin routes.
- **Fan:** read-only browsing + own profile/password/avatar. **Admin cannot manage fan accounts and nobody can change a user's role/team.**
- **Squad privacy:** draft/pending squads are visible only to the owning manager and admins; fans and rivals get an empty list with `Squad is private while in draft state.` Final squads are public (to logged-in users).
- **No audit-log viewer, no contact-message viewer, no notifications UI.** `audit_log` and `contact_messages` are write-only from the UI's point of view.

## 5. Squad engine `[OK]` (changes the SRS wording)
| Rule | Browser (`series.js`) | Server (`app.py`) | Database |
|---|---|---|---|
| Min 11 | Yes (blocks submit) | **Yes, on final submit only** | No |
| Max | **25** | **30** (error `Too many players selected`) | No |
| ≥1 wicketkeeper | **Yes** | **No** | No |
| Players belong to own team | n/a | Yes (`Squad contains players that are not in your team`) | Yes (trigger) |
| Locked after final | Yes | Yes (409) | Yes (trigger) |
- Draft save: 0–30 players, no keeper check. State machine: `pending → draft → final` (pending → final directly is allowed); `final` is permanent. No unlock, no deadline, no captain/vice-captain UI.
- Submit uses native `window.confirm`: `Finalize and submit tournament squad with N players for <team>? Once finalized, this squad cannot be edited.` Transaction is atomic (`BEGIN IMMEDIATE`).
- **"Squad Strength" is not a rating**: the figure is just `squad.length` ("Total players").
- **Squad Mix:** roles are normalised to 4 buckets; percentages use `Math.round`, and Bowlers receive the remainder so the bar totals 100%. Colours: Wicket-keeper `#b4ff2c`, Batsman `#6fd3ff`, All-rounder `#ffb84d`, Bowler `#ff8fa3` (this mapping differs from my documents). Classes: `.sv-squad-status-badge` (`.sv-badge-ok`/`.sv-badge-empty`), `.sv-distribution-meter`, `.sv-role-card`.

## 6. Mapping the 14 SRS wireframes to the real app
| SRS wireframe | Real screen | What changes in the report |
|---|---|---|
| 1 Landing | `landing.html` (public); `index.html` is the logged-in dashboard | Add dashboard; contact modal is real |
| 2 Login | `login.html` | Fields: email, password, show/hide, Remember me, Forgot password (shows "not available yet") |
| 3 Fan registration | `signup.html` | Has confirm-password; placeholder says 6 chars but backend needs 8 |
| 4 Manager registration | `register-manager.html?token=` | Assigned team + invited email are read-only; fields: full name, password, confirm |
| 5 Teams | `teams.html` | **Remove win/loss**; see C10 for other fields |
| 6 Roster | `roster.html?team=` | **One table with role filter pills** (not four sections); has CSV export |
| 7 Players | `players.html` | Search, team dropdown, role pills, cards |
| 8 Player modal | `#playerCardModal` | **No career stats / ICC rank**: shows photo, role, team, nationality, DOB, batting style, bowling style, order/position |
| 9 Series | `series.html` | No dates/status; View Squad / Select Squad buttons |
| 10 Select squad | `#squadSelectModal` | Counter 11–25, role counts, keeper rule, Save Draft, Submit & Lock; no deadline |
| 11 View squad | `#squadViewModal` | "Total players" (not strength), segmented bar, 4 role cards, player cards |
| 12 Admin dashboard | `admin.html` | Tabs: Manager Accounts & Invitations; Platform Branding. Manager-coverage cards, invite form, managers table, pending invitations. **No audit log, no user table, no total teams/players cards** |
| 13 Admin editor | `#teamModal` (teams.html) and `#playerModal` (players.html) + delete modals | Not on admin.html; managers can also edit own players |
| 14 Admin series | `#createSeriesModal` + delete modal on `series.html` | Fields: series name, type, teams (≥2); see C13 for "submission matrix" |

## 7. Tests `[OK]`
17 collected, **16 passed, 1 skipped, 62.46 s** (`test_series_status_transitions_and_terminal` skipped because series status was removed). Covered: RBAC/unauthenticated 401, privilege escalation, cross-team isolation, one manager/one invite per team, expired-invite auto-revoke, revoked manager session killed, manager delete, squad min-11 + lock, draft privacy, change_log scoping, no sensitive leakage. **Not tested:** wicketkeeper rule, >25 limit, sliding session, contact rate limit, image pipeline. No performance measurements exist anywhere.
Playwright scripts (`scratch/`): modal traversal, admin console, removal checks, squad modal metrics, zoom 100%/90% (`#sv-sidebar` scrollHeight = clientHeight = 658 px).

## 8. Statements to REMOVE or REWRITE in the SRS
1. "12 entities / 13 tables" → 15 application tables.
2. "64-char hex token stored in SQLite" → URL-safe token, SHA-256 hash stored.
3. "Invitation expires in 7 days" → 3 days. "Admin → Console / Manager → Series after login" → all go to `index.html`. "Logout → landing" → `login.html`.
4. "Win/loss records", "ICC rankings", "career runs/wickets/averages", "batting/bowling career metrics" → remove.
5. "Squad Strength rating" → "Total players". "Squad Strength composite from rankings" → remove.
6. "Deadlines", "extend deadline", "admin unlock", "captain/vice-captain", dates/format on series → remove.
7. "Notification system / receive targeted notifications / notifications table" → remove (dropped).
8. "Admin audit-log viewer", "user accounts table for all users", "total teams/players/users cards on admin" → remove.
9. "Admin Player/Team Editor" and "Admin Series Management" as admin pages → modals on teams/players/series pages.
10. "Team roster in four segmented sections" → single table with filter pills.
11. "Player modal loaded by JSON fetch" → opened from data already loaded in the page.
12. "Admin only edits players" → manager can edit own-team players.
13. "Server enforces 11–25 and ≥1 wicketkeeper" → see decision D1.
14. "Fully offline / zero third-party reliance" → Google Fonts and FlagCDN fallback need internet.
15. "5 MB upload limit" → 3 MB. "Binds 0.0.0.0" → 127.0.0.1, debug mode.
16. "Seeded fan account" → none exists. Admin email is `admin@cricket.com`, not `.org`.
17. Colour tokens (`#b7ff2a`, `#38bdf8`, `#fbbf24`, `#fb7185`) → real values in section 5.
18. Test counts/time (24.11 s) → 62.46 s. Test list in the plan's section 27 (>25 rejection, keeper, trigger abort, session expiry) → use the real list in section 7.
19. "Win/loss, 'Men/Women' filter, captain" → pending C10.

## 9. Open conflicts (sent to Anti Gravity in round 2)
C1 Guest access to teams/players/series; C2 `platform_settings` vs `app_settings`; C3 test-artifact team "South Africa" and "Ireland"; C4 role spelling in DB; C5 stats overview numbers; C6 audit_log FK; C7 password-hash evidence; C8 Squad table rows; C9 signup redirect; C10 teams.html fields; C11 profile.js; C12 column names in API table; C13 series page controls; C14 screenshots; C15 `--port` argument; C16 team delete wording; C17 25-pick cap in UI.

## 10. Decisions for you
- **D1 Squad rules:** the server does not check the wicketkeeper rule or the 25 cap. Either (a) add those two checks to `app.py` (a few lines) plus tests, then the SRS can say "server-enforced"; or (b) keep the code and write the SRS as "enforced in the interface; server enforces min 11, max 30". I recommend (a).
- **D2 Test data:** the DB holds test artifacts (team "South Africa", series like "Log Series"). Clean them (on a copy) before final screenshots.
- **D3 Squad Strength:** call it "Squad Size" in the SRS (recommended), or build a real formula.
- **D4 Fan account:** create a demo fan account for screenshots; the DB has none.
- **D5 Small fixes:** signup placeholder says 6 characters but the backend needs 8.
