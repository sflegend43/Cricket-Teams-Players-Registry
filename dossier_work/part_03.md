# PART 3: Workspace Inventory

## 3.1 Annotated Directory Structure

The project workspace contains active production code, test suites, developer verification tooling, and archived prototype artifacts from earlier design phases.

```text
Cricket Team & Player Registry/
├── [ACTIVE] Core Backend
│   ├── app.py                      # Flask backend, 70 routes (18 static + 52 JSON API), SQLite txn wrapper
│   ├── rbac.py                     # Security middleware, session hashing, RBAC decorators, rate limiting
│   ├── migrations.py               # Idempotent DDL migration engine (v1 through v14)
│   ├── media.py                    # Pillow image validation, EXIF stripping, LANCZOS resizing, 3MB limit
│   ├── cricket_stats.db            # Live SQLite 3.50.4 database (15 tables, 2 triggers, 5 named indexes)
│   ├── requirements.txt            # Python dependencies (flask, werkzeug, pillow, pytest)
│   └── Start_App.bat               # Windows loop launcher for browser and Flask server
│
├── [ACTIVE] Frontend Web Application (HTML5 Pages)
│   ├── index.html                  # Authenticated Dashboard with overview statistics & quick modals
│   ├── landing.html                # Public Guest Landing showcase & contact form modal
│   ├── login.html                  # User Authentication page (Email/Password, show/hide password)
│   ├── signup.html                 # Fan Self-Registration page (Fullname, Email, Password, Confirm)
│   ├── register-manager.html       # Invited Manager Registration (Token verification & Password set)
│   ├── teams.html                  # Teams Directory Catalogue & Admin Add/Edit/Delete modals
│   ├── roster.html                 # Team Roster view, Role Filter Pills, Player Detail modal
│   ├── players.html                # Universal Player Registry with Search, Role Filters, CRUD modals
│   ├── series.html                 # Tournaments & Bilateral Series view, Squad Selection & View modals
│   ├── admin.html                  # Admin Console (Manager Invitations, Active Managers, Branding)
│   └── profile.html                # User Profile & Security (Name/Email, Avatar upload, Password change)
│
├── [ACTIVE] Client Logic & Design System
│   ├── app.css                     # Primary stylesheet (24,389 lines): tokens, layout, modals, badges
│   ├── navbar.css                  # Capsule floating navigation header stylesheet
│   ├── navbar.js                   # Dynamic navigation bar injection, role-based navlinks, mobile drawer
│   ├── shell.js                    # Authenticated session guard (redirects guests to landing.html), toasts
│   ├── auth.js                     # Login submission controller & localStorage session writer
│   ├── signup.js                   # Fan signup validation and submission controller
│   ├── teams.js                    # Teams directory controller & CRUD modal manager
│   ├── roster.js                   # Team roster client, player card viewer, manager add player
│   ├── players.js                  # Global player directory client, search/filter, CRUD modal manager
│   └── series.js                   # Series directory, manager squad selection, squad composition viewer
│
├── [ACTIVE] Static Assets & Media
│   └── images/
│       ├── teams/                  # Official national team crest medals (PNG)
│       ├── players/                # Official national player portraits (PNG/JPG)
│       └── uploads/                # Sanitized user/admin uploads
│           ├── avatars/            # User profile avatars (UUID filenames, max 512x512)
│           ├── branding/           # Site logos and brand marks (UUID filenames, max 512x512)
│           ├── flags/              # Custom national team flags (UUID filenames, max 400x300)
│           └── players/            # Custom player portraits (UUID filenames, max 600x800)
│
├── [TEST] Automated Test Suite
│   └── tests/
│       └── test_rbac_constraints.py # 17 collected pytest tests (16 passed, 1 skipped)
│
├── [TOOLING] Analysis & Verification Tools
│   ├── dossier_work/               # Isolated working directory: db_copy.sqlite, scripts, spec parts
│   ├── scratch/                    # Developer test scripts, Playwright verification scripts, modal shots
│   ├── verification/               # Historical verification scripts and audit dumps
│   └── .agents/                    # Antigravity agent skills (antislop, antislop-ui, gravitas)
│
└── [LEGACY/UNUSED] Deprecated Prototypes & Decommissioned Artifacts
    ├── console/                    # Early static prototype of admin console (abandoned)
    ├── Create Series/              # Early static mockup of series creation modal (abandoned)
    ├── Dash Board/                 # Early static mockup of dashboard (abandoned)
    ├── Data Seed/                  # Old standalone seed scripts superseded by migrations
    ├── Player Card/                # Old CSS/HTML mockups of player cards (abandoned)
    ├── Player Page/                # Deprecated version of player directory (abandoned)
    ├── Player select/              # Early mockup of player select dialog (abandoned)
    ├── Players Pics/               # Raw unprocessed source images (superseded by images/players)
    ├── series page/                # Early series table mockups (abandoned)
    ├── series squad/               # Early squad viewer mockups (abandoned)
    ├── Team Directory/             # Early team directory mockups (abandoned)
    ├── SRS Report/                 # Reference prototype SRS document for Car Showroom (41 pages)
    ├── srs_analysis/               # Early requirement analysis drafts
    ├── backups/                    # Database backups from earlier development milestones
    ├── components/                 # Abandoned HTML component fragments
    ├── lib/                        # Abandoned third-party libraries
    ├── login update/               # Deprecated login screen mockups
    ├── transitions.js              # Dead code: abandoned ball-by-ball match scoring sync logic
    ├── style.css                   # Deprecated legacy stylesheet (superseded by app.css)
    ├── patch_all.py, phase12.py    # Old migration patch scripts (superseded by migrations.py)
    └── seed_data.py, seed_players.py # Legacy initial seed scripts (superseded by live database state)
```

---

## 3.2 Classification & Justification Matrix

| Classification | Definition | Evidence / Inclusion Rule | Total Files |
|---|---|---|---|
| **ACTIVE** | Executed, loaded, or served during normal web application runtime. | Imported by `app.py`, included in HTML `<script>` / `<link>`, or actively queried in SQLite. | 45 files |
| **TEST** | Executed exclusively during quality assurance and automated test runs. | Located in `tests/` directory; executed by `pytest`. | 1 file |
| **TOOLING** | Scripts and scratchpad files used by developers and auditors for analysis. | Located in `scratch/`, `verification/`, `dossier_work/`, `.agents/`. | 321 files |
| **LEGACY/UNUSED** | Historical prototypes, abandoned experiments, and superseded files. | Completely absent from HTML `<script>` tags, unused by `app.py`, or superseded by migrations. | 209 files |
| **DOC** | Documentation markdown files recording project notes and plans. | `.md` files outside active skill directories (`architecture.md`, `rules.md`, etc.). | 18 files |
| **UNKNOWN** | Auxiliary configuration and lock files. | `.gitignore`, `opencode.jsonc`, etc. | 21 files |

---

## 3.3 Active File Catalogue

| File Path | Lines | Size (Bytes) | SHA-256 (Short) | Primary Purpose | Loaders / Callers |
|---|---|---|---|---|---|
| `app.py` | 1,532 | 67,942 | `49635f7560a6` | Core Flask REST server, route catalog, transaction wrapper | `Start_App.bat`, Python interpreter |
| `rbac.py` | 308 | 10,816 | `13a2ebf914b1` | Session hashing, sliding expiry, `@access`, rate limiters | `app.py`, `tests/test_rbac_constraints.py` |
| `migrations.py` | 390 | 18,283 | `5428fb12d763` | Schema migrations v1-v14, table DDL, triggers | `app.py` (startup), CLI |
| `media.py` | 90 | 3,365 | `7303f2ff11a9` | Image processing, LANCZOS resize, EXIF strip, UUID | `app.py` upload routes |
| `cricket_stats.db` | 15 tables | 1,228,800 | Dynamic SQLite | Live persistent relational database engine | `app.py`, `rbac.py`, `migrations.py` |
| `requirements.txt` | 4 | 60 | `eb78370129a3` | Package specifications (flask, werkzeug, pillow, pytest)| Pip package manager |
| `Start_App.bat` | 21 | 606 | `d2df79e2a4be` | Windows startup script and auto-restart loop | Operating system shell |
| `app.css` | 24,389 | 149,145 | `84fe45c36195` | Comprehensive design system, CSS variables, modal styling| All 11 HTML pages |
| `navbar.css` | 385 | 9,592 | `20d297ffda7b` | Floating capsule header & mobile drawer styling | All 11 HTML pages |
| `navbar.js` | 363 | 13,590 | `617b019318b7` | Dynamic navbar injection & role-aware menu building | All 11 HTML pages |
| `shell.js` | 44 | 1,429 | `8f070183ee42` | Session authentication guard & toast flash system | `index`, `teams`, `roster`, `players`, `series` |
| `auth.js` | 114 | 3,733 | `79c8d55fa61e` | Login controller, authentication API caller | `login.html` |
| `signup.js` | 121 | 5,454 | `f796120536ef` | Fan signup controller & client-side validation | `signup.html` |
| `teams.js` | 498 | 22,597 | `4840505d97ec` | Teams directory client & CRUD modal controllers | `teams.html` |
| `roster.js` | 563 | 25,707 | `303ad8f09d84` | Team roster controller, role filtering, player modal | `roster.html` |
| `players.js` | 618 | 26,330 | `5078518be46b` | Global players catalogue client & CRUD modal manager | `players.html` |
| `series.js` | 6,612 | 79,919 | `16867e3fa4f4` | Tournaments client, squad picker, squad mix analyzer | `series.html` |
| `index.html` | 511 | 30,551 | `15e478553258` | Authenticated overview dashboard | Browser / Flask static route |
| `landing.html` | 231 | 14,357 | `a793a525a743` | Public unauthenticated marketing landing page | Browser / Flask static route |
| `login.html` | 118 | 9,145 | `602b9dc3f140` | User login interface | Browser / Flask static route |
| `signup.html` | 140 | 10,966 | `c874b21696aa` | Public fan registration interface | Browser / Flask static route |
| `register-manager.html` | 134 | 8,680 | `7c2513f5082d` | Manager invitation redemption interface | Browser / Flask static route |
| `teams.html` | 240 | 12,606 | `9db0938479e0` | National teams catalogue view | Browser / Flask static route |
| `roster.html` | 246 | 14,315 | `cf797be982e0` | Team player roster view | Browser / Flask static route |
| `players.html` | 243 | 14,329 | `3f7bc22d645e` | Global player directory view | Browser / Flask static route |
| `series.html` | 277 | 28,929 | `2b8a07c4c3e8` | Tournaments and series view | Browser / Flask static route |
| `admin.html` | 913 | 73,049 | `2b7b5dc66099` | System administrator console | Browser / Flask static route |
| `profile.html` | 224 | 13,337 | `11d33bb2155e` | User profile and account settings view | Browser / Flask static route |

---

## 3.4 Static Assets Inventory

### 1. National Team Crest Medals (`images/teams/`)
The system bundles 10 official team crest images representing the 10 national cricket boards:
- `afghanistan-cricket-logo.png`
- `australia-cricket-logo.png`
- `bangladesh-cricket-logo.png`
- `england-cricket-logo.png`
- `india-cricket-logo.png`
- `new-zealand-cricket-logo.png`
- `pakistan-cricket-logo.png`
- `south-africa-cricket-logo.png`
- `sri-lanka-cricket-logo.png`
- `west-indies-cricket-logo.png`

### 2. Player Portraits (`images/players/`)
Contains 250 high-resolution player portraits corresponding to the 250 rows in the `Players` table, organized by national team.

### 3. User Uploads Directory (`images/uploads/`)
- `images/uploads/avatars/`: Stores profile avatars uploaded via `POST /api/me/avatar`. Files are converted to PNG/JPEG, resized to max 512x512, and named with a 32-character UUID hex string.
- `images/uploads/branding/`: Stores custom brand logos uploaded via `POST /api/admin/settings/logo`.
- `images/uploads/flags/`: Stores custom team flags uploaded via `POST /api/teams/<name>/flag`.
- `images/uploads/players/`: Stores updated player portraits uploaded via `POST /api/players/<pid>/portrait`.
