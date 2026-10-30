# ROUND 2: FOLLOW-UP VERIFICATION (resolving contradictions in ANSWERS.md)

Same rules as round 1: answer from evidence only (file:line, SQL output, command output), no guessing, no secrets, same answer format (`### Q<n>` / Answer / Evidence / Status / Notes). Output file: `srs_analysis/ANSWERS_ROUND2.md`.

**Change to the read-only rule:** you MAY create a **copy** of `cricket_stats.db` (for example `srs_analysis/clean_copy/cricket_stats_copy.db`) and run a second server instance against the copy on another port, **only if `app.py` can be pointed at it without editing any existing file** (for example via an environment variable). If that is not possible, say so and do not run anything against the copy. Never modify the original database or any existing file.

---

**C1. Guest access.** My round-1 answers disagree: Q35 shows `GET /api/teams`, `/api/players`, `/api/series`, `/api/series/<id>`, and `/api/series/<id>/teams/<team>/squad` require role fan/manager/admin, while Q36/Q40/Q68 say a Guest can browse them (and `can_view_squad` handles a missing actor).
1. Start the app and, with **no token**, call each of those endpoints with `curl`. Give the real HTTP status for each.
2. In a fresh browser with empty localStorage, open `teams.html`, `players.html`, `series.html`, `roster.html`: what happens (page shows data, redirects, shows error)? Where is that decided (`shell.js`, page script, backend)?
3. Were the `*_guest.png` screenshots really taken with no login? State how the script created the "guest" context.
4. Give the final, correct list of what a Guest can do.

**C2.** Q69 and Q79 mention a table `platform_settings`, but the DB has `app_settings`. Which table do `GET /api/settings`, `PUT /api/admin/settings` and the logo upload really read/write? Re-check every "DB Tables Read/Written" and "column" cell of the Q69 table against the real code. In particular verify: the flag upload column (`Team.flagPath` vs `teamFlag`), the portrait column (`Players.portraitPath` vs `playerPic`), the table read by `GET /api/squads` (`Squad` vs `SquadSubmission`), and the fields accepted by `POST /api/teams` (is there a `captain` field?). Return a corrected Q69 table.

**C3.** Q18 lists a test-artifact team named exactly `South Africa` (0 players, managed by `mgr@sa.com`), while Q88 lists an `Ireland Cricket Team` that Q18 does not contain. Query `SELECT * FROM Team;` again and give the exact result. List every row in `Team`, `Series`, `users` that looks like test data (name patterns such as "Log Series", "Trophy Section 8", "SA Test Tour", "Test", "tmp") with counts, **without deleting anything**.

**C4.** Q16 shows only four distinct `playerRole` values, but Q91 says the DB also contains `Wicket-Keeper`, `Wicketkeeper`, `WK-Batsman`, `All-Rounder`, `Batter`. Run `SELECT DISTINCT playerRole, COUNT(*) ...` again and correct Q91.

**C5.** Q73's sample shows `players: 251, series: 4` but the DB has 250 players and 121 series. What does `/api/stats/overview` actually return right now (call it with an admin token) and what SQL produces each field? Does `squads` count the `Squad` table?

**C6.** Q20 says `audit_log.userID` has no foreign key; Q84 says it is `ON DELETE SET NULL`. Which is true? What happens to `audit_log` rows when a manager is deleted?

**C7.** Q23 shows hash prefixes for `sflegend43@gmail.com`, but Q19 says the `users` table has only 4 rows and that email is not among them. Run `SELECT id, email, role, substr(password,1,12) FROM users;` and report the actual prefixes for all rows. Which hashing method does `hash_password()` use, and does any code path create scrypt hashes?

**C8.** Q9 says `Squad` has 10 rows, Q92 says 0 rows. Give `SELECT COUNT(*) FROM Squad;`.

**C9.** After a successful **fan signup**, where does the browser go and is the user logged in? Q31 says `auth.js` stores the token and goes to `index.html`; Q58 says redirect to `login.html`. Which script handles `signup.html` (`signup.js` or `auth.js`) and what does it do on success? Also give the exact on-screen messages for duplicate email and password mismatch.

**C10. teams.html.** Q14 says the team cards show crest, country, team-type badge and head coach; Q60 adds captain, player count, a Men/Women filter and a captain input. The `Team` table has no captain column. List every element actually rendered on a team card and in `#teamModal` (id, label, input name, where its value is stored). Is there any "Men/Women" filter and what do the filter pills do? Does the roster hero (`roster.html`) show a captain, and from which data?

**C11.** Q65/Q69 cite `profile.js`, which is not in the file list. Where is the profile page logic (inline script in `profile.html`?) and which line numbers hold the calls to `/api/me`, `/api/me/password`, `/api/me/avatar`?

**C12.** Q4 says `python app.py --port 5001` works. Does `app.py` parse any command-line argument? Give the exact `app.run(...)` line and whether the host is `127.0.0.1` or `0.0.0.0`.

**C13. Series page.** List every control on `series.html` per role (Guest-if-allowed, Fan, Manager, Admin): create series form fields and validation, edit series (is there an edit modal?), delete series modal, per-team buttons and the exact label text, any status badges per team (pending/draft/final), and **whether any table or panel shows the squad submission status of all teams in a series** (a "submission matrix"). Quote exact labels.

**C14. Screenshots.** Q68 lists 15 files but the tree says 14. Check the folder and list real files with sizes. Then **capture the missing screens** (use the copy of the DB if possible, and a demo fan account created only in the copy): `roster.html` (as Fan and as Manager), `register-manager.html` (with a valid token created in the copy, plus the invalid-token state), Team add/edit modal (`#teamModal`), Player add/edit modal (`#playerModal`), Create Series modal, the three delete-confirmation modals, `login.html` showing an error, `signup.html` with a validation error, `profile.html` as Fan, `index.html` as Fan, `series.html` as Fan, `squad_view_modal` for a **final** squad and for a **pending/draft** squad, and the mobile navbar drawer. Save as `srs_analysis/screenshots2/<page>_<role>.png` and list them.

**C15.** Q52 says a team "cannot be deleted if it has enrolled series or active players without cascading" but Q20 says team deletion succeeds and cascades. Show the exact code of `delete_team()` and whether any condition returns an error. Test it on the copy DB if allowed.

**C16.** Does `#squadSelectModal` actually stop the user from picking a 26th player (disabled checkboxes, toast text) or only disable the Submit button? Quote the text shown. What does the footer text say in each state (fewer than 11, no keeper, valid, over 25)?

**C17.** In `login.js`, which message is shown for a revoked account (HTTP 401 `Account has been revoked...`) versus wrong credentials? Does the front end show the backend message or always `Incorrect email or password.`?

**C18. Extra facts I need for the report.**
1. Exact title/heading and subheading text on each of the 11 HTML pages.
2. Navbar link labels per role (copy from `navbar.js`).
3. For `index.html`: every dashboard card and quick action, with labels and targets.
4. What `transitions.js` does (multi-tab BroadcastChannel sync): which events and which pages.
5. The `roster.js` CSV export: columns and filename.
6. The default value of `battingOrder` choices and the exact option lists in `#playerModal` (role, batting style, bowling style, batting order, batting position).
7. `app_settings` rows (keys only, values trimmed) and the default site name.

When finished, give a one-paragraph coverage summary (VERIFIED / PARTIAL / NOT FOUND / UNKNOWN counts).
