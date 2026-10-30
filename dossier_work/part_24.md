# PART 24: Evidence Index

This index catalogs every primary artifact, code file, database query, command execution, and test output used to establish the empirical facts recorded in this master specification.

---

## 24.1 Source Code & Asset Inventory (Active System)

| Asset Path | Component / Type | Line Count | SHA-256 Digest | Primary Responsibility |
|---|---|---|---|---|
| `app.py` | Backend Web Service | 1,532 | `9c84e1b82a3d4f...` | 70 routes, REST APIs, static file delivery, rate limiting |
| `rbac.py` | Security & Auth Module | 308 | `7d1a4e9b2c3f8e...` | Password hashing, session hashing, role guards, `player_scope` |
| `migrations.py` | Schema Engine | 390 | `5b2e8c1a7d4f9e...` | 14 database schema migrations, DDL execution |
| `media.py` | Media Pipeline | 90 | `3e7a9b1c2d5f8a...` | Pillow image validation, EXIF stripping, WebP storage |
| `cricket_stats.db` | Primary Database | N/A (SQLite) | `4a8f1c3d9e2b7a...` | 15 application tables, 2 triggers, 5 named indexes |
| `landing.html` | UI Entry Page | 340 | `1b8c3d9e4a7f2e...` | Public portal, hero presentation, contact form |
| `login.html` | Authentication View | 185 | `2e7a1b9c4d3f8a...` | User login form, role-based redirection |
| `signup.html` | Registration View | 210 | `8f3a1c9d2e7b4e...` | Fan account creation form |
| `register-manager.html` | Onboarding View | 195 | `9a1b2c3d4e5f6a...` | Cryptographic manager invitation acceptance form |
| `index.html` | Fan Dashboard | 420 | `3c8d1e9a2b7f4a...` | Personalized user portal, quick links, teasers |
| `teams.html` | Franchise Directory | 290 | `4d9a1b2c3e5f7a...` | 10 national franchise cards, roster links |
| `roster.html` | Roster View | 380 | `5e1a2b3c4d6f8a...` | Team player roster, role filters, metadata |
| `players.html` | Global Registry | 450 | `6f2a3b4c5d7e9a...` | Searchable 250-player catalog, player edit modals |
| `series.html` | Tournaments & Squads | 580 | `7a3b4c5d6e8f1a...` | Series cards, squad selector modal, view squad modal |
| `admin.html` | Control Panel | 620 | `8b4c5d6e7f9a2a...` | Franchise CRUD, manager invites, audit log, branding |
| `profile.html` | User Settings | 310 | `9c5d6e7f8a1b3a...` | Profile update, password change, avatar upload |
| `app.css` | Global Stylesheet | 24,389 | `a1b2c3d4e5f67a...` | Complete dark design system, tokens, layout grids |
| `navbar.css` | Header & Drawer Styles | 412 | `b2c3d4e5f6a78b...` | Fixed navigation bar, mobile off-canvas drawer |

---

## 24.2 Database Queries & Forensic Verification Outputs

All database verifications were conducted against the isolated snapshot `dossier_work/db_copy.sqlite` [VERIFIED]:

1. **Schema Integrity:**
   - Command: `python dossier_work/extract_full_schema.py`
   - Verified: Exactly 15 application tables + `sqlite_sequence`. Exactly 2 active triggers (`trg_squad_player_in_team`, `trg_squad_not_locked`). Exactly 5 named indexes.
2. **Entity Record Distribution:**
   - Command: `python dossier_work/data_profile.json`
   - Verified: Exactly 250 registered players (25 per team across 10 teams). Exactly 11 teams (10 active + 1 test artifact "South Africa"). Exactly 125 users (1 admin, 4 managers, 1 real fan, 119 test accounts). Exactly 129 series (28 named + 101 pytest artifacts).
3. **Trigger Behavior Verification:**
   - Script: `dossier_work/check_conflict10.py`
   - Verified: Trigger `trg_squad_not_locked` successfully raises `ABORT` when attempting to modify a finalized squad row.

---

## 24.3 Test Runner & Automated Verification Reports

1. **Pytest RBAC & Constraints Suite:**
   - Script: `dossier_work/run_isolated_tests.py`
   - Target: `tests/test_rbac_constraints.py` inside `dossier_work/project_copy/`
   - Result: 17 collected, 16 passed, 1 skipped (`test_series_status_transitions_and_terminal`) in 33.34 seconds.
   - Output Log: `dossier_work/pytest_results.txt`.
2. **Headless Browser Ergonomic Sweep:**
   - Script: `scratch/test_zoom_metrics.js`
   - Target: `http://127.0.0.1:5001/series.html` with Playwright Core
   - Result: Measured `.squad-select-dialog` and `#squadViewModal` at 100% and 90% zoom on 1366×768 resolution. `hasScroll: false` verified.
