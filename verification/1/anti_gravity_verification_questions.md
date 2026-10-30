# VERIFICATION QUESTIONNAIRE: Cricket Team & Player Registry System

## INSTRUCTIONS FOR ANTI GRAVITY (read fully before starting)

I am writing a formal SRS report for this project. My documents may contain mistakes, so **before I write anything**, I need verified facts from the real code. This is a fact-finding task only. **Do not write the report. Do not suggest what the answers "should" be.**

### Rules
1. **Read-only.** Do not modify, rename, delete or reformat any existing file, the database, or assets. The only file you create is `srs_analysis/ANSWERS.md` (plus optional screenshots in `srs_analysis/screenshots/`).
2. **Answer from evidence only**: source code, the real `cricket_stats.db`, tests you actually ran, or the running app. If you cannot determine something, write `UNKNOWN` and say what you checked. Never guess.
3. **Answer every question**, in order, using the question numbers below. Do not skip, merge or summarise questions.
4. **Use this exact answer format for every question:**

```
### Q<number>
**Answer:** <direct answer, exact values/strings>
**Evidence:** <file:line, function name, SQL query + result, or command + output>
**Status:** VERIFIED | PARTIAL | NOT FOUND | UNKNOWN
**Notes:** <only if something is unexpected or conflicting; otherwise "None">
```
5. Quote **exact** strings (labels, messages, status values, role names) as they appear in code, inside backticks.
6. For anything run (pytest, app start, SQL, Playwright), include the real command and the real output (trimmed to the relevant lines). Do not claim results you did not observe.
7. **No secrets:** never print password hashes, tokens or keys. Emails and roles only.
8. At the very top of `ANSWERS.md` put: workspace tree, list of files read, list of files that could not be read, commands run, and the date.
9. At the very end add: **"Extra findings"**: anything important in the code that none of my questions covered (extra pages, endpoints, tables, roles, features, bugs, dead code).

---

## SECTION 1: Project and technology

**Q1.** List every file and folder in the workspace (tree, 3 levels deep), marking which are used by the running app and which are unused/leftover.
**Q2.** Exact versions of Python, Flask, Werkzeug, SQLite (`sqlite3.sqlite_version`), pytest, Playwright and any other dependency (from `requirements.txt` and actual imports). Is anything imported but not in `requirements.txt`, or the reverse?
**Q3.** Does the app use Jinja2 templates (`render_template`, `templates/` folder) or does it serve static `.html` files? Show how each page is served (route and function).
**Q4.** On which host and port does the app start? What is the exact start command, and does `Start_App.bat` do anything extra?
**Q5.** What is the `max_content_length` (upload limit) and which file types are accepted for uploads (portraits, flags, avatars, logo)? Where is the validation (frontend, backend or both)?
**Q6.** Does the frontend use any external CDN, font, library or API (anything loaded from the internet)? List each one.
**Q7.** Approximate line counts of `app.py`, `rbac.py`, `migrations.py`, `app.css`, and every `.js` and `.html` file (actual `wc -l` output).

## SECTION 2: Database (run real queries against `cricket_stats.db`)

**Q8.** Output of `SELECT name, type FROM sqlite_master ORDER BY type, name;` (all tables, indexes, triggers, views).
**Q9.** How many tables exist in total, and which are they? Is there a table named `Squad`, and is it read or written by any code path (grep all usages)?
**Q10.** For every table: the full `CREATE TABLE` statement as stored in `sqlite_master`, plus row count.
**Q11.** Full text of every trigger and every index.
**Q12.** Current value in `schema_version` (max version) and the list of migrations defined in `migrations.py`, with a one-line description of what each really does.
**Q13.** Complete column list of the `Series` table. Do columns for dates, format, season, status or deadline exist at all? Does any code, template or JS still read or write them?
**Q14.** Complete column list of `Team`. Is there any win/loss, matches played, ranking or record column anywhere? Does any UI show win/loss or record data, and where does it come from?
**Q15.** Complete column list of `Players`. Where do the displayed career statistics come from (runs, wickets, batting average, strike rate, bowling average, economy, ICC ranking)? Name the table, column, JSON file, seed script or hard-coded source for each.
**Q16.** List the distinct values currently stored in `Players.playerRole`, with counts. Which exact string is used for the wicketkeeper role? Which exact string do the backend validation and frontend validation compare against? Do they match?
**Q17.** List the distinct values in `Players.battingOrder`, `battingStyle`, `bowlingStyle`, and `Series.seriesType`.
**Q18.** List all teams (name, country, head coach, manager name, team type) and the number of players per team.
**Q19.** List all users: id, fullname, email, role, teamName, status (no passwords/hashes). List all series with their teams and each team's `SquadSubmission.status`.
**Q20.** What are the ON DELETE rules for every foreign key? What happens (observe or trace, do not modify the real DB; use a temporary copy if you need to test) when an admin deletes: (a) a team that has players, a manager and an open invitation, (b) a player who is in a series squad, (c) a series with drafts?
**Q21.** Do `change_log` and `audit_log` contain rows? Which actions write to each (list every call site)? Does any action write to neither?
**Q22.** Are there any tables or columns that exist in the DB but are never used by code, or used by code but missing from the DB?

## SECTION 3: Authentication, sessions, security

**Q23.** Which function hashes passwords and with which exact method/parameters (show the code and the prefix pattern of one stored hash, e.g. `pbkdf2:sha256:...` or `scrypt:...`, without the full hash)?
**Q24.** How is the login session token created, what exactly is stored in the DB (raw token or hash, and which hash), what exactly does the client store and where (cookie, localStorage, sessionStorage), and how is it sent on each request?
**Q25.** Session lifetime: exact `expiresAt` duration, is it extended on activity (sliding), and what happens on expiry?
**Q26.** What does logout do on server and client? Where does each role land after logout?
**Q27.** Invitation tokens: how generated (bytes, function), what is stored, expiry duration, single-use enforcement, revocation, is the invited email enforced at registration, and what happens if the invited email and the registration email differ?
**Q28.** Exact validation on registration: required fields, email format check, case-insensitive duplicate check, password minimum length/complexity, and the **exact error messages** returned for each failure (with HTTP status codes) for both fan and manager registration.
**Q29.** Does the fan registration form have a confirm-password field? List every input of `signup.html` and `register-manager.html` with its id, type, label and placeholder.
**Q30.** Exact error/success messages and HTTP codes for login: wrong email, wrong password, revoked account, missing fields, expired session.
**Q31.** After a successful login, where is each role redirected to (admin, manager, fan)? Show the code.
**Q32.** Is there rate limiting, login-attempt limiting, CSRF protection, CORS configuration, or security headers? Show what exists.
**Q33.** Is every SQL statement parameterised? List any place where SQL is built with string concatenation or f-strings.
**Q34.** Is `/api/seed` (or any seed/reset route) protected? By what? Are there any API routes with no authentication or role check that modify data?

## SECTION 4: Roles and permissions

**Q35.** List every route in `app.py` (HTML and API) in a table: method, path, function name, decorator/auth check, required role(s), line number.
**Q36.** Build the real permission matrix (Guest, Fan, Manager, Admin) for these actions, stating for each whether it is enforced in the backend, the database, only the frontend, or not at all: browse teams/players/series; view player modal; view series squad; submit contact message; edit own profile/password/avatar; receive notifications; draft squad; submit/lock squad; create invitation; revoke/reinstate/delete manager; create/edit/delete team; create/edit/delete player; reassign player team; upload portrait/flag; create/edit/delete series; view audit log; view admin statistics; reseed database.
**Q37.** Can a manager call `PUT /api/players/<pid>`? Under which conditions (any player or only own team's)? Can a manager call any other admin-style endpoint?
**Q38.** Can an admin manage fan accounts (revoke, reinstate, delete, change role)? Is there any endpoint or UI to change a user's role or team?
**Q39.** Can a manager access another team's squad draft via the API? Show the check that prevents it.
**Q40.** What does a Guest see versus a logged-in Fan on every page (nav items, buttons, hidden sections)? Show where each difference is decided (`navbar.js`, `shell.js`, backend, etc.).

## SECTION 5: Squad drafting engine

**Q41.** Exact squad rules enforced: minimum, maximum, wicketkeeper requirement, captain/vice-captain rules. For each rule state where it is enforced (frontend JS, backend endpoint, DB trigger) with line numbers, and the exact error message and HTTP status when it fails at each layer.
**Q42.** Is saving a **draft** also validated, or only the final submit? What is the minimum/maximum allowed for a draft?
**Q43.** Describe the full state machine of `SquadSubmission.status` (`pending`, `draft`, `final`): every transition, what triggers it (endpoint), who may trigger it, and the resulting side effects (notifications, change_log, audit_log).
**Q44.** Does any code exist that **unlocks** a final squad (admin or otherwise), changes a final squad, or enforces a deadline/date? Search all files for: `unlock`, `deadline`, `lock`, `final`, `endDate`, `startDate`, `expires` and report every hit.
**Q45.** Does any code let a manager set captain or vice-captain in the squad modal? Where is `isCaptain` / `isViceCaptain` used?
**Q46.** **Squad Strength:** give the exact formula, all inputs, weights, rounding and where it is computed (backend or frontend). Show the code. If the computation is a placeholder or fake, say so.
**Q47.** **Squad Mix:** exact way role counts and percentages are computed (rounding method, handling of totals that do not add to 100), the colours used for each role, and the CSS class names of the badge, bar and four role cards.
**Q48.** Does the "Submit & Lock Squad" action show a confirmation dialog? Show its exact text and buttons. Is the submit one atomic transaction?
**Q49.** What does a Fan or Guest see in the View Squad modal for a team whose status is `pending` or `draft`? Is a non-final squad visible publicly? Show the code.

## SECTION 6: Admin features

**Q50.** List every control on `admin.html` (every button, form, input, table, tab and panel) with element id, label, the JS function it triggers, and the API it calls. Are Team/Player editors and Series management separate pages or sections of this page?
**Q51.** Does the admin have an audit-log viewer, a user table, a statistics overview and a contact-messages viewer in the UI? Show each.
**Q52.** For team and player deletion: is it a hard delete or an archive? Is there a "safety check" or confirmation dialog? Show the exact text.
**Q53.** For images: is there a file upload, a path text field, or both? Where are uploaded files saved and how are they named?
**Q54.** Series creation: list every input, validation, minimum number of teams, uniqueness checks, and exact error messages. What does creating a series also create (`SeriesTeams`, `SquadSubmission`, notifications)?
**Q55.** Invitation creation: every input, validation, the exact message shown when the team already has an active manager or an open invitation, the link/token format shown to the admin, and whether the admin can list/revoke invitations in the UI.

## SECTION 7: Pages, elements and states (for the wireframes)

For each page below answer: file name and route, who can open it, where users arrive from, where they go next, the visual layout from top to bottom, and an **element list** (id, class, visible text/label, type, JS handler, API call, result) plus the loading, empty, error and unauthorized states with their exact texts.

**Q56.** `landing.html` (and what is `index.html` used for: is it the public landing page or a logged-in dashboard?)
**Q57.** `login.html`
**Q58.** `signup.html`
**Q59.** `register-manager.html`
**Q60.** `teams.html`
**Q61.** `roster.html`
**Q62.** `players.html` including the player profile modal `#playerModal` (which statistics fields it displays)
**Q63.** `series.html` including `#squadSelectModal` and `#squadViewModal`
**Q64.** `admin.html` (each section)
**Q65.** `profile.html`
**Q66.** The navigation bar: items shown for Guest, Fan, Manager and Admin (exact labels and targets), and the mobile drawer behaviour.
**Q67.** Are there any other pages, modals, drawers, or popups in the project not listed above (for example the landing contact modal, toast system, notification panel)?
**Q68.** If the app can be run, capture screenshots at 100% zoom of every page and modal as Guest, Fan, Manager (Pakistan) and Admin, saved as `srs_analysis/screenshots/<page>_<role>.png`. List the files. If the app cannot be run, say why.

## SECTION 8: API directory

**Q69.** For every API endpoint: method, path, purpose, auth/role, request body/params (with validation rules), success response (status and JSON shape), every error response (status and message), DB tables read/written, side effects (`change_log`, `audit_log`, notifications), and which frontend file calls it. Present as one table. Mark endpoints that nothing in the frontend calls.
**Q70.** Do `/api/events` (SSE), `/api/events/ticket` and `/api/changes` work, and does any frontend file use them? Which pages react to live changes?
**Q71.** Notifications: types, who receives them, which actions create them, which endpoints read/mark them, and whether any UI shows them (bell, badge, panel) now that `inbox.html` is gone.
**Q72.** `POST /api/contact`: validation, where messages are stored, and can an admin read them in the UI?
**Q73.** `GET /api/stats/overview`: exact fields returned and where they are displayed.

## SECTION 9: Tests

**Q74.** Run `pytest` (or tell me exactly why it cannot run). Report: collected, passed, failed, skipped, duration, and the full list of test names with PASS/FAIL/SKIP.
**Q75.** For each test: what it asserts and which rule or requirement it covers. Which test is skipped, and why?
**Q76.** List the Playwright / verification scripts in `scratch/` and `_verify/`, what each measures, and whether you ran them with real results.
**Q77.** Are there any features or rules (squad limits, lockout, cross-team isolation, token expiry, upload limits, role checks) that have no automated test?
**Q78.** Has any performance figure (search time, modal load time, login time) been measured anywhere in the project? Show the measurement. If none exists, say so.

## SECTION 10: Claims in my documents to confirm or refute

For each statement, answer **TRUE / FALSE / PARTLY**, with evidence and the corrected statement if not fully true.

**Q79.** "The database has 12 primary entities." (my other document says 13 tables plus supporting tables).
**Q80.** "Search and filter in the Players page run client-side with no page reload."
**Q81.** "Clicking a player card loads the profile modal data by a JSON fetch."
**Q82.** "Team roster groups players into Batsmen, Bowlers, All-Rounders and Wicketkeepers." Show the grouping code and the exact heading labels.
**Q83.** "A manager account is bound to exactly one team and a team can have only one active manager." Show the enforcement.
**Q84.** "Deleting or deactivating a team or player cascades appropriately, removing pending draft memberships while preserving audit records."
**Q85.** "The Admin Console shows metric overview cards (total teams, players, users)."
**Q86.** "The interface works at 100% and 90% zoom with no scrollbar in `#squadViewModal`." Report what the verification script actually checks and its real output.
**Q87.** "The design uses a dark theme with accent `#b7ff2a` and role colours `#b7ff2a`, `#38bdf8`, `#fbbf24`, `#fb7185`." Confirm against `app.css`.
**Q88.** "Teams in the system are Pakistan, India, Australia, England, South Africa with the listed head coaches." Compare with the real data.
**Q89.** "The platform has 50+ endpoints." Give the real count.
**Q90.** "Fans can see win/loss records, ICC rankings and detailed career statistics." Show exactly what is displayed.

## SECTION 11: Final extra checks

**Q91.** List every place where a role name, status value or role string is hard-coded in more than one place and any inconsistency in spelling or capitalisation (for example `Wicket-Keeper` vs `Wicketkeeper`, `All-Rounder` vs `Allrounder`).
**Q92.** List known bugs, TODO/FIXME comments, dead code, unused files, commented-out features, and unfinished functionality.
**Q93.** List any feature that exists in code but is **not** mentioned in the following feature list: public landing, teams directory, team roster, players registry with modal, series with squad select/view modals, squad draft/submit/lock, fan signup, manager token signup, login/logout, admin console, invitations, team/player/series CRUD, notifications, audit log, profile page, contact form.
**Q94.** Any limitation a reader of the SRS should know about (for example hard-coded data, single-process server, no HTTPS, no email sending for invitations, no password reset, no pagination).

---

When finished, give a one-paragraph **coverage summary**: how many questions are VERIFIED, PARTIAL, NOT FOUND and UNKNOWN, and what you could not check and why.
