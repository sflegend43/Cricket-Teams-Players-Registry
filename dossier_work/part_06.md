# PART 6: Page-by-Page Specifications

---

## PAGE-001: Public Landing Showcase (`landing.html`)

- **File Path:** `landing.html`
- **Canonical Route:** `/` (also `/landing`, `/landing.html`)
- **Primary Purpose:** Public promotional showcase introducing the registry, advertising core capabilities, providing direct guest onboarding routes (Register/Login), and offering an unauthenticated contact message dispatch channel.
- **Access & Role Guards:** Public unauthenticated access. If an authenticated user visits, `landing.html` allows viewing or clicking to Dashboard.
- **Entry Points:** Direct navigation to domain root `http://127.0.0.1:5001/`; redirect target from `shell.js` when an unauthenticated guest attempts to access protected routes.
- **Exit Points:**
  - Clicking "Register Now" / "Register" -> `signup.html`
  - Clicking "Login" / "Log in" -> `login.html`
  - Clicking "Contact" -> Opens `#contactModal`
- **Exact Page Title:** `<title>Cricket Team & Player Registry | Official Platform</title>`
- **Headings Structure:**
  - `H1`: `The Official Cricket Team & Player Registry`
  - `H2`: `Registry Features`, `Tournament Series Management`, `Get in Touch`

### ASCII Layout Sketch (PAGE-001)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro         Home   Features   Contact           [Login] [Register]  |
+---------------------------------------------------------------------------------------+
|  HERO SECTION                                                                         |
|                                                                                       |
|  THE OFFICIAL CRICKET TEAM & PLAYER REGISTRY                                          |
|  A standardized, institutional registry governing national cricket teams, verified  |
|  player rosters, and tournament squad submissions.                                    |
|                                                                                       |
|  [ Register Now -> ]           [ Login to Portal ]                                    |
|                                                                                       |
+---------------------------------------------------------------------------------------+
|  FEATURES GRID                                                                        |
|  +--------------------+  +--------------------+  +--------------------+               |
|  | [ICO] Teams Registry|  | [ICO] Verified     |  | [ICO] Tournament   |               |
|  | Official national  |  | Certified profiles |  | Two-stage squad    |               |
|  | team directory &   |  | with bowling &    |  | drafting & locked   |               |
|  | coaching staff.    |  | batting orders.    |  | final submissions.  |               |
|  +--------------------+  +--------------------+  +--------------------+               |
+---------------------------------------------------------------------------------------+
|  FOOTER                                                                               |
|  (c) 2026 Cricket Team & Player Registry        Home | Register | Login | Contact     |
+---------------------------------------------------------------------------------------+
|  MODAL CONTAINER (#contactModal)                                                      |
|  +---------------------------------------------------------------------------------+  |
|  | Send a Message                                                            [X]   |  |
|  | Name:    [ Full Name                                    ]                       |  |
|  | Email:   [ Email Address                                ]                       |  |
|  | Message: [ Your inquiry or feedback...                  ]                       |  |
|  |          [ Send Message ]                                                       |  |
|  +---------------------------------------------------------------------------------+  |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-001 (`landing.html`)

| ELEM ID | Element Label / Accessible Name | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-001-01` | "Register Now" (Hero CTA) | Link Button | `.hero-cta-pri` | Hero Section | All | Always | click | Navigates to `signup.html` | Page redirect | N/A | `[VERIFIED: landing.html:42]` |
| `ELEM-001-02` | "Login to Portal" (Hero CTA) | Link Button | `.hero-cta-sec` | Hero Section | All | Always | click | Navigates to `login.html` | Page redirect | N/A | `[VERIFIED: landing.html:43]` |
| `ELEM-001-03` | "Contact" (Nav / Footer link)| Button Link | `a[href="#contact"]`| Header / Footer | All | Always | click | Opens `#contactModal` | Modal visible | N/A | `[VERIFIED: landing.html:180]` |
| `ELEM-001-04` | "Close dialog" (&times;) | Button | `#closeContactModal`| `#contactModal` | All | Always | click | Hides `#contactModal` | Modal hidden | N/A | `[VERIFIED: landing.html:195]` |
| `ELEM-001-05` | "Your Name" | Text Input | `#contactName` | `#contactModal` | All | Modal open | input | Form binding | Value captured | Inline validation | `[VERIFIED: landing.html:200]` |
| `ELEM-001-06` | "Your Email" | Email Input | `#contactEmail` | `#contactModal` | All | Modal open | input | Form binding | Value captured | Inline validation | `[VERIFIED: landing.html:205]` |
| `ELEM-001-07` | "Your Message" | Textarea | `#contactMsg` | `#contactModal` | All | Modal open | input | Form binding | Value captured | Inline validation | `[VERIFIED: landing.html:210]` |
| `ELEM-001-08` | "Send Message" | Submit Button| `#sendContactBtn` | `#contactModal` | All | Form valid | click | `POST /api/contact` | "Message received" toast | Server error toast | `[VERIFIED: landing.html:215]` |

---

## PAGE-002: User Authentication Portal (`login.html`)

- **File Path:** `login.html`
- **Canonical Route:** `/login` (also `/login.html`)
- **Primary Purpose:** Authenticates registered users (`fan`, `manager`, `admin`) via email and password, writes authorization tokens to client storage, and redirects to the dashboard.
- **Entry Points:** Navbar "Login" link; redirect target on logout; redirect target after registration.
- **Exit Points:**
  - Successful login -> `index.html` (for all roles) [VERIFIED: `auth.js:63`].
  - Clicking "Sign up" -> `signup.html`.
  - Clicking "Forgot password?" -> Displays contact administrator alert banner.
- **Exact Page Title:** `<title>Cricket Registry | Login</title>`
- **Headings Structure:**
  - `H1`: `Welcome Back`
  - `H2`: `Sign in to Cricket Registry`

### ASCII Layout Sketch (PAGE-002)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] Cricket Registry                                          [Home] [Register]  |
+---------------------------------------------------------------------------------------+
|  +---------------------------------------------------------------------------------+  |
|  | [CRICKET BALL ICON]                                                             |  |
|  | Sign in to Cricket Registry                                                     |  |
|  | Enter your verified credentials to access your dashboard.                       |  |
|  |                                                                                 |  |
|  | [ ! ERROR BANNER: Invalid email or password                     ] (Hidden/Active)|  |
|  |                                                                                 |  |
|  | Email address                                                                   |  |
|  | [ @ | you@example.com                                         ]                 |  |
|  |                                                                                 |  |
|  | Password                                         [Forgot password?]             |  |
|  | [ * | ********************                     ] [EYE TOGGLE]                   |  |
|  |                                                                                 |  |
|  | [ Sign In -> ]                                                                 |  |
|  |                                                                                 |  |
|  | Don't have an account?  [Sign up]                                               |  |
|  +---------------------------------------------------------------------------------+  |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-002 (`login.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-002-01` | "Email address" | Email Input | `#email` | Login Card | Guest | Always | input / blur | `auth.js` validation | Valid email format | "Enter a valid email" | `[VERIFIED: login.html:60]` |
| `ELEM-002-02` | "Password" | Password Input| `#password` | Login Card | Guest | Always | input | Form binding | Value captured | "Enter password" | `[VERIFIED: login.html:72]` |
| `ELEM-002-03` | "Show password" | Icon Toggle | `button.lg-eye` | Password Input | Guest | Always | click | Toggles `type="text/password"`| Eye icon toggles | N/A | `[VERIFIED: login.html:75]` |
| `ELEM-002-04` | "Forgot password?" | Button Link | `#forgot-pw` | Login Card | Guest | Always | click | Displays modal notice | Notice banner shown | N/A | `[VERIFIED: login.html:68]` |
| `ELEM-002-05` | "Sign In" | Submit Button| `#login-btn` | Login Card | Guest | Not busy | submit | `POST /api/login` | Redirect to `index.html`| Error banner text | `[VERIFIED: login.html:85]` |
| `ELEM-002-06` | Alert Box | Banner Box | `#login-error` | Login Card | Guest | On API error | dynamic | Displays API error string| N/A | Exact server message | `[VERIFIED: login.html:50]` |
| `ELEM-002-07` | "Sign up" | Anchor Link | `a[href="signup.html"]`| Footer Link | Guest | Always | click | Navigates to `signup.html` | Page redirect | N/A | `[VERIFIED: login.html:95]` |

---

## PAGE-003: Fan Self-Registration (`signup.html`)

- **File Path:** `signup.html`
- **Canonical Route:** `/signup` (also `/signup.html`)
- **Primary Purpose:** Allows public cricket enthusiasts to register a personal fan account (`role = 'fan'`).
- **Entry Points:** Navbar "Register" pill; Login page "Sign up" link; Landing page hero CTA.
- **Exit Points:**
  - Successful registration -> `login.html` (window redirect, does NOT auto-login) [VERIFIED: `signup.js:113`].
  - "Log in" anchor link -> `login.html`.
- **Exact Page Title:** `<title>Cricket Registry | Sign Up</title>`
- **Headings Structure:**
  - `H1`: `Your Cricket Journey Starts Here`
  - `H2`: `Create Your Account`

### ASCII Layout Sketch (PAGE-003)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] Cricket Registry                                          [Home] [Log in]    |
+---------------------------------------------------------------------------------------+
|  LEFT HERO COPY                       |  SIGNUP FORM CARD                             |
|                                       |                                               |
|  JOIN THE REGISTRY                    |  Create Your Account                          |
|  Your Cricket Journey Starts Here     |  Get started in less than a minute.           |
|                                       |                                               |
|  - Manage Teams (Organize squads)     |  Full name                                    |
|  - Track Players (Keep records)       |  [ User Icon | Your Name                 ]    |
|  - Explore Stats (Get insights)       |                                               |
|                                       |  Email address                                |
|                                       |  [ Mail Icon | you@example.com           ]    |
|                                       |                                               |
|                                       |  Password                                     |
|                                       |  [ Lock Icon | At least 6 characters ] [EYE]  |
|                                       |                                               |
|                                       |  Confirm password                             |
|                                       |  [ Lock Icon | Re-enter your password ] [EYE] |
|                                       |                                               |
|                                       |  [ Create Account -> ]                        |
|                                       |                                               |
|                                       |  Already have an account?  [Log in]           |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-003 (`signup.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-003-01` | "Full name" | Text Input | `#fullname` | Signup Card | Guest | Always | input / blur | `signup.js:check.fullname` | Valid text | "Enter your full name." | `[VERIFIED: signup.html:65]` |
| `ELEM-003-02` | "Email address" | Email Input | `#email` | Signup Card | Guest | Always | input / blur | `signup.js:check.email` | Valid email | "Enter a valid email address" | `[VERIFIED: signup.html:74]` |
| `ELEM-003-03` | "Password" | Password Input| `#password` | Signup Card | Guest | Always | input / blur | `signup.js:check.password` | Valid string | "Password must be at least 6 characters." | `[VERIFIED: signup.html:83]` |
| `ELEM-003-04` | "Confirm password"| Password Input| `#confirm` | Signup Card | Guest | Always | input / blur | `signup.js:check.confirm` | Matches pw | "Passwords do not match." | `[VERIFIED: signup.html:96]` |
| `ELEM-003-05` | Password Eye Toggles| Button Toggle| `[data-toggle-password]`| Input Box | Guest | Always | click | Toggles `text/password` | Visible text | N/A | `[VERIFIED: signup.html:84,97]`|
| `ELEM-003-06` | "Create Account" | Submit Button| `#signup-btn` | Signup Card | Guest | Not busy | submit | `POST /api/register` | Redirect to `login.html` | Exact API error string | `[VERIFIED: signup.html:105]` |
| `ELEM-003-07` | "Log in" | Anchor Link | `a[href="login.html"]` | Form Footer | Guest | Always | click | Navigates to `login.html` | Page redirect | N/A | `[VERIFIED: signup.html:112]` |

---

## PAGE-004: Manager Token Registration (`register-manager.html`)

- **File Path:** `register-manager.html`
- **Canonical Route:** `/register-manager` (also `/register-manager.html`)
- **Primary Purpose:** Redeems a cryptographically secure, admin-issued invitation token (`?token=...`) to onboard a new Team Manager (`role = 'manager'`) permanently bound to a designated national team.
- **Entry Points:** Admin invitation URL emailed or copied: `http://127.0.0.1:5001/register-manager.html?token=<token>`.
- **Exit Points:** Successful registration (HTTP 201) auto-logs in the manager, stores credentials, and redirects to `index.html`.
- **Exact Page Title:** `<title>Cricket Registry | Manager Registration</title>`
- **Headings Structure:**
  - `H1`: `Manager Onboarding`
  - `H2`: `Claim Your Team Management Access`

### ASCII Layout Sketch (PAGE-004)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] Cricket Registry                                          [Home] [Login]     |
+---------------------------------------------------------------------------------------+
|  +---------------------------------------------------------------------------------+  |
|  | MANAGER ONBOARDING                                                              |  |
|  | Complete registration to activate management credentials for your national team|  |
|  |                                                                                 |  |
|  | [ ! STATUS BANNER: Validating invitation token... ]            (Info/Success/Bad)|  |
|  |                                                                                 |  |
|  | Assigned National Team (Locked from invitation)                                 |  |
|  | [ Shield | Pakistan Cricket Team                            ] [LOCKED / READONLY]|  |
|  |                                                                                 |  |
|  | Authorized Email Address (Locked from invitation)                               |  |
|  | [ Mail   | manager@pakistan.com                             ] [LOCKED / READONLY]|  |
|  |                                                                                 |  |
|  | Full Name                                                                       |  |
|  | [ User   | Pakistan Team Manager                            ]                   |  |
|  |                                                                                 |  |
|  | Set Management Password                                                         |  |
|  | [ Lock   | ********************                             ] [EYE TOGGLE]      |  |
|  |                                                                                 |  |
|  | [ Activate Manager Account -> ]                                                 |  |
|  +---------------------------------------------------------------------------------+  |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-004 (`register-manager.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-004-01` | Invitation Status Banner | Alert Box | `#token-status` | Card Top | Guest | Always | load | `GET /api/invitations/<token>` | "Invitation verified" | "Invalid or expired token" | `[VERIFIED: register-manager.html:45]` |
| `ELEM-004-02` | "Assigned Team" | Text Input | `#teamName` | Form | Guest | Readonly | N/A | Auto-filled from API | Displays team name | N/A | `[VERIFIED: register-manager.html:55]` |
| `ELEM-004-03` | "Authorized Email" | Email Input | `#email` | Form | Guest | Readonly | N/A | Auto-filled from API | Displays email | N/A | `[VERIFIED: register-manager.html:65]` |
| `ELEM-004-04` | "Full Name" | Text Input | `#fullname` | Form | Guest | Valid token | input | Form binding | Value captured | "Enter full name" | `[VERIFIED: register-manager.html:75]` |
| `ELEM-004-05` | "Password" | Password Input| `#password` | Form | Guest | Valid token | input | Form binding | Value captured | "8-128 chars" | `[VERIFIED: register-manager.html:85]` |
| `ELEM-004-06` | "Activate Account"| Submit Button | `#reg-btn` | Form | Guest | Token valid | submit | `POST /api/register/manager` | Redirect to `index.html`| Exact API error | `[VERIFIED: register-manager.html:105]`|

---

## PAGE-005: Authenticated Dashboard Overview (`index.html`)

- **File Path:** `index.html`
- **Canonical Route:** `/index` (also `/index.html`, `/dashboard`)
- **Primary Purpose:** Central authenticated command landing displaying overview statistics, quick operational links, recent tournament series cards, and quick modal inspection drawers.
- **Access & Role Guards:** Authenticated users only. `shell.js:43` redirects unauthenticated visitors to `landing.html`.
- **Exact Page Title:** `<title>Cricket Registry | Dashboard</title>`
- **Headings Structure:**
  - `H1`: `Platform Overview`
  - `H2`: `Quick Statistics`, `Action Center`, `Recent Tournaments`

### ASCII Layout Sketch (PAGE-005)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [User Avatar] |
+---------------------------------------------------------------------------------------+
|  DASHBOARD OVERVIEW                                                                   |
|                                                                                       |
|  STATISTICS ROW                                                                       |
|  +------------------+  +------------------+  +------------------+  +----------------+ |
|  | TOTAL TEAMS      |  | ACTIVE PLAYERS   |  | TOURNAMENTS      |  | FINAL SQUADS   | |
|  | 10               |  | 250              |  | 129              |  | 87             | |
|  +------------------+  +------------------+  +------------------+  +----------------+ |
|                                                                                       |
|  ACTION CARDS                                                                         |
|  +------------------------+  +------------------------+  +--------------------------+ |
|  | [ICO] National Teams   |  | [ICO] Player Directory |  | [ICO] Series Governance  | |
|  | Browse official teams, |  | Search 250 certified   |  | View active tournaments  | |
|  | logos, flags & rosters.|  | international athletes |  | & select/view squads.    | |
|  | [ Explore Teams -> ]   |  | [ Search Players -> ]  |  | [ Browse Series -> ]     | |
|  +------------------------+  +------------------------+  +--------------------------+ |
|                                                                                       |
|  RECENT TOURNAMENTS PREVIEW                                                           |
|  +----------------------------------------------------------------------------------+ |
|  | Asia Champions Trophy 2026   [Bilateral]                                         | |
|  | Teams: Pakistan Cricket Team vs Indian Cricket Team                              | |
|  | [ View Tournament Squads ]                                                       | |
|  +----------------------------------------------------------------------------------+ |
+---------------------------------------------------------------------------------------+
|  MODAL: #squadsModal (Quick Squad Inspection)                                         |
|  MODAL: #seriesModal (Quick Tournament Details)                                       |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-005 (`index.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-005-01` | "Total Teams" Stat | Text Counter | `#stat-teams-count` | Stats Row | All Roles | Always | load | `GET /api/stats/overview` | Number rendered (10) | "0" | `[VERIFIED: index.html:50]` |
| `ELEM-005-02` | "Active Players" Stat| Text Counter | `#stat-players-count`| Stats Row | All Roles | Always | load | `GET /api/stats/overview` | Number rendered (250) | "0" | `[VERIFIED: index.html:58]` |
| `ELEM-005-03` | "Tournaments" Stat | Text Counter | `#stat-series-count` | Stats Row | All Roles | Always | load | `GET /api/stats/overview` | Number rendered (129) | "0" | `[VERIFIED: index.html:66]` |
| `ELEM-005-04` | "Final Squads" Stat | Text Counter | `#stat-squads-count` | Stats Row | All Roles | Always | load | `GET /api/stats/overview` | Number rendered (87) | "0" | `[VERIFIED: index.html:74]` |
| `ELEM-005-05` | "Explore Teams" CTA | Link Button | `.act-card-teams` | Action Card | All Roles | Always | click | Navigates to `teams.html` | Page redirect | N/A | `[VERIFIED: index.html:95]` |
| `ELEM-005-06` | "Search Players" CTA | Link Button | `.act-card-players` | Action Card | All Roles | Always | click | Navigates to `players.html` | Page redirect | N/A | `[VERIFIED: index.html:105]`|
| `ELEM-005-07` | "Browse Series" CTA | Link Button | `.act-card-series` | Action Card | All Roles | Always | click | Navigates to `series.html` | Page redirect | N/A | `[VERIFIED: index.html:115]`|
| `ELEM-005-08` | Quick Squads Modal | Dialog Box | `#squadsModal` | Modal Layer | All Roles | Open state | click | Renders squad summary list | Modal visible | Modal hidden | `[VERIFIED: index.html:210]`|

---

## PAGE-006: National Teams Directory (`teams.html`)

- **File Path:** `teams.html`
- **Canonical Route:** `/teams` (also `/teams.html`)
- **Primary Purpose:** Directory of all registered national cricket teams. Displays team crest medals, country flags, coaching staff, and roster links. Provides Administrator CRUD actions to create, update, and delete teams.
- **Access & Role Guards:** Authenticated users only. `shell.js:43` redirects unauthenticated visitors to `landing.html`.
- **Role Differences:**
  - `Admin`: Sees "+ Add Team" primary action button in header; sees Edit (pencil) and Delete (trash) icon buttons on every team card.
  - `Manager` & `Fan`: Do NOT see Add Team button; do NOT see edit or delete tools on cards.
- **Exact Page Title:** `<title>Cricket Registry | Teams</title>`
- **Headings Structure:**
  - `H1`: `National Teams`
  - `H2`: Subtitle: `Official International Registry`

### ASCII Layout Sketch (PAGE-006)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [User Avatar] |
+---------------------------------------------------------------------------------------+
|  NATIONAL TEAMS                                            [ + Add Team ] (Admin Only)|
|  Official International Registry                           [ Filter Search Box        |
|                                                                                       |
|  TEAMS GRID (10 Teams Registered)                                                     |
|  +-------------------------------------+  +-------------------------------------+     |
|  | [BACKGROUND HERO FLAG]   [National] |  | [BACKGROUND HERO FLAG]   [National] |     |
|  |                           [ED] [RM] |  |                           [ED] [RM] |     |
|  |            [TEAM CREST MEDAL]       |  |            [TEAM CREST MEDAL]       |     |
|  | Pakistan Cricket Team               |  | Indian Cricket Team                 |     |
|  | [FLAG] Pakistan                     |  | [FLAG] India                        |     |
|  | ----------------------------------- |  | ----------------------------------- |     |
|  | COUNTRY: Pakistan                   |  | COUNTRY: India                      |     |
|  | HEAD COACH: Mike Hesson             |  | HEAD COACH: Gautam Gambhir          |     |
|  | [ View Roster  (25 Players) ]       |  | [ View Roster  (25 Players) ]       |     |
|  +-------------------------------------+  +-------------------------------------+     |
+---------------------------------------------------------------------------------------+
|  MODAL: #addTeamModal (Admin Add Team)                                                |
|  MODAL: #editTeamModal (Admin Edit Team & Flag Upload)                                |
|  MODAL: #deleteTeamModal (Admin Confirm Team Delete with Pre-flight Blockers)         |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-006 (`teams.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-006-01` | "+ Add Team" | Button | `#btn-add-team` | Page Header | Admin Only | Always | click | Opens `#addTeamModal` | Modal visible | N/A | `[VERIFIED: teams.html:45]` |
| `ELEM-006-02` | "Search teams..." | Search Input | `#team-search` | Search Bar | All Roles | Always | input | `teams.js:renderTeams` | Real-time filter | "No teams match" | `[VERIFIED: teams.html:52]` |
| `ELEM-006-03` | "Edit team" (Pencil) | Icon Button | `button[data-action="edit"]`| Card Hero | Admin Only | Always | click | Opens `#editTeamModal` | Form populated | N/A | `[VERIFIED: teams.js:328]` |
| `ELEM-006-04` | "Delete team" (Trash)| Icon Button | `button[data-action="delete"]`| Card Hero | Admin Only | Always | click | Opens `#deleteTeamModal`| Modal visible | N/A | `[VERIFIED: teams.js:329]` |
| `ELEM-006-05` | "View Roster" | Button Link | `.btn-view-roster` | Card Footer | All Roles | Always | click | Navigates to `roster.html?team=...` | Page redirect | N/A | `[VERIFIED: teams.js:353]` |
| `ELEM-006-06` | "Save Team" | Submit Button| `#save-team-btn` | `#addTeamModal` | Admin Only | Form valid | click | `POST /api/teams` | Card added to grid | Exact API error string | `[VERIFIED: teams.html:120]` |
| `ELEM-006-07` | "Update Team" | Submit Button| `#update-team-btn`| `#editTeamModal` | Admin Only | Form valid | click | `PUT /api/teams/<name>` | Card refreshed | Exact API error string | `[VERIFIED: teams.html:180]` |
| `ELEM-006-08` | "Upload Flag" | File Input | `#team-flag-file` | `#editTeamModal` | Admin Only | File chosen | change | `POST /api/teams/<name>/flag`| Flag preview updated| "Unsupported format" | `[VERIFIED: teams.html:165]` |
| `ELEM-006-09` | "Confirm Delete" | Danger Button| `#confirm-del-team`| `#deleteTeamModal`| Admin Only | Always | click | `DELETE /api/teams/<name>` | Team removed | "Cannot delete team..."| `[VERIFIED: teams.html:220]` |

---

## PAGE-007: Team Player Roster (`roster.html`)

- **File Path:** `roster.html`
- **Canonical Route:** `/roster` (also `/roster.html`, accepts `?team=<TeamName>`)
- **Primary Purpose:** Detailed team roster inspection view. Displays team banner, crest medal, coaching staff, manager name, role distribution counters, interactive role filter pills, and a responsive grid of player cards.
- **Access & Role Guards:** Authenticated users only. `shell.js:43` redirects unauthenticated visitors to `landing.html`.
- **Role Differences:**
  - `Admin`: Can add players to this team via "+ Add Player" button; can edit any player card.
  - `Manager (Own Team)`: Can add players to their own team; can edit own team players.
  - `Manager (Rival Team)` & `Fan`: Read-only. Cannot see "+ Add Player" or edit/delete buttons on player cards.
- **Exact Page Title:** `<title>Cricket Registry | Team Roster</title>`
- **Headings Structure:**
  - `H1`: `<TeamName> Roster` (e.g. `Pakistan Cricket Team Roster`)
  - `H2`: Subtitle: `Official Contracted Squad`

### ASCII Layout Sketch (PAGE-007)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [User Avatar] |
+---------------------------------------------------------------------------------------+
|  ROSTER HERO BANNER                                                                   |
|  [TEAM CREST MEDAL]   Pakistan Cricket Team               [ + Add Player ] (Mgr/Admin)|
|                       Country: Pakistan | Coach: Mike Hesson | Manager: Saim Qazi     |
|                                                                                       |
|  ROLE FILTER PILLS                                                                    |
|  [ All (25) ]  [ Batsman (6) ]  [ Bowler (10) ]  [ All-Rounder (6) ]  [ Keeper (3) ]  |
|                                                                                       |
|  ROSTER PLAYERS GRID                                                                  |
|  +--------------------+  +--------------------+  +--------------------+               |
|  | [PORTRAIT PIC]     |  | [PORTRAIT PIC]     |  | [PORTRAIT PIC]     |               |
|  | Babar Azam         |  | Shaheen Afridi     |  | Mohammad Rizwan    |               |
|  | [BATSMAN]          |  | [BOWLER]           |  | [WICKET-KEEPER]    |               |
|  | Bat: Right-Hand    |  | Bat: Left-Hand     |  | Bat: Right-Hand    |               |
|  | Order: Top Order   |  | Order: Tail        |  | Order: Top Order   |               |
|  | [ View Profile ]   |  | [ View Profile ]   |  | [ View Profile ]   |               |
|  +--------------------+  +--------------------+  +--------------------+               |
+---------------------------------------------------------------------------------------+
|  MODAL: #playerCardModal (Interactive Player Detail Card & Specialty Breakdown)       |
|  MODAL: #addPlayerModal (Manager/Admin Add Player to this Team)                       |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-007 (`roster.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-007-01` | "+ Add Player" | Button | `#btn-add-roster-player`| Hero Section | Mgr (Own) / Admin| Always | click | Opens `#addPlayerModal` | Modal visible | N/A | `[VERIFIED: roster.html:60]` |
| `ELEM-007-02` | Role Filter Pill: All | Button Pill | `.rf-pill[data-role="all"]`| Filter Bar | All Roles | Always | click | Filters grid to all 25 | Active pill state | N/A | `[VERIFIED: roster.js:210]` |
| `ELEM-007-03` | Role Pill: Batsman | Button Pill | `.rf-pill[data-role="Batsman"]`| Filter Bar| All Roles | Always | click | Filters grid to batters | Active pill state | N/A | `[VERIFIED: roster.js:215]` |
| `ELEM-007-04` | Role Pill: Bowler | Button Pill | `.rf-pill[data-role="Bowler"]` | Filter Bar| All Roles | Always | click | Filters grid to bowlers | Active pill state | N/A | `[VERIFIED: roster.js:220]` |
| `ELEM-007-05` | Role Pill: AllRounder| Button Pill | `.rf-pill[data-role="AllRounder"]`| Filter Bar| All Roles | Always | click | Filters to allrounders | Active pill state | N/A | `[VERIFIED: roster.js:225]` |
| `ELEM-007-06` | Role Pill: Keeper | Button Pill | `.rf-pill[data-role="WicketKeeper"]`| Filter Bar| All Roles | Always | click | Filters to keepers | Active pill state | N/A | `[VERIFIED: roster.js:230]` |
| `ELEM-007-07` | "View Profile" | Button | `.btn-view-player` | Player Card | All Roles | Always | click | Opens `#playerCardModal` | Modal populated | N/A | `[VERIFIED: roster.js:310]` |
| `ELEM-007-08` | Close Player Modal | Button | `#close-player-card` | `#playerCardModal` | All Roles | Modal open | click | Hides `#playerCardModal` | Modal hidden | N/A | `[VERIFIED: roster.html:190]`|

---

## PAGE-008: Universal Player Catalogue (`players.html`)

- **File Path:** `players.html`
- **Canonical Route:** `/players` (also `/players.html`)
- **Primary Purpose:** Comprehensive multi-team searchable player registry. Enables filtering by country, role specialty, and search keyword. Allows Admins and authorized Managers to add, edit, portrait-upload, and delete players.
- **Access & Role Guards:** Authenticated users only. `shell.js:43` redirects unauthenticated visitors to `landing.html`.
- **Role Differences:**
  - `Admin`: Can add any player; can edit/delete any player; can upload any portrait.
  - `Manager`: Can edit only players belonging to own team (`p.canEdit == true`); can upload portraits for own players; cannot delete rival players or reassign team.
  - `Fan`: Read-only. No edit/delete actions rendered.
- **Exact Page Title:** `<title>Cricket Registry | Players</title>`
- **Headings Structure:**
  - `H1`: `Player Registry`
  - `H2`: Subtitle: `Certified International Athletes`

### ASCII Layout Sketch (PAGE-008)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [User Avatar] |
+---------------------------------------------------------------------------------------+
|  PLAYER REGISTRY                                           [ + Add Player ] (Mgr/Admin)|
|  Certified International Athletes                                                     |
|                                                                                       |
|  CONTROLS BAR                                                                         |
|  [ Search player name...         ]  [ All Countries v ]   [ All Roles v ]             |
|                                                                                       |
|  PLAYERS TABLE / CARDS GRID                                                           |
|  +------+-----------------------+---------------------+-------------+---------------+ |
|  | PIC  | NAME                  | TEAM                | ROLE        | ACTIONS       | |
|  +------+-----------------------+---------------------+-------------+---------------+ |
|  | [O]  | Babar Azam            | Pakistan Cricket Tm | [BATSMAN]   | [VIEW] [EDIT] | |
|  | [O]  | Virat Kohli           | Indian Cricket Team | [BATSMAN]   | [VIEW] [EDIT] | |
|  | [O]  | Pat Cummins           | Australian Cricket  | [BOWLER]    | [VIEW] [EDIT] | |
|  | [O]  | Rashid Khan           | Afghanistan Cricket | [BOWLER]    | [VIEW] [EDIT] | |
|  +------+-----------------------+---------------------+-------------+---------------+ |
+---------------------------------------------------------------------------------------+
|  MODAL: #addModal (Create Player)                                                     |
|  MODAL: #editModal (Update Player, Edit Role/Batting/Bowling, Upload Portrait)       |
|  MODAL: #deleteModal (Confirm Player Deletion)                                       |
|  MODAL: #playerCardModal (Player Detail Pop-up)                                       |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-008 (`players.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-008-01` | "+ Add Player" | Button | `#btn-open-add` | Header | Mgr / Admin | Always | click | Opens `#addModal` | Modal visible | N/A | `[VERIFIED: players.html:40]` |
| `ELEM-008-02` | Search Players | Search Input | `#player-search` | Controls Bar | All Roles | Always | input | `players.js:filter` | Table re-filtered | "No players found" | `[VERIFIED: players.html:48]` |
| `ELEM-008-03` | Country Filter | Select | `#countrySelect` | Controls Bar | All Roles | Always | change | `players.js:filter` | Table re-filtered | N/A | `[VERIFIED: players.html:52]` |
| `ELEM-008-04` | Role Filter | Select | `#roleSelect` | Controls Bar | All Roles | Always | change | `players.js:filter` | Table re-filtered | N/A | `[VERIFIED: players.html:56]` |
| `ELEM-008-05` | "Edit" Button | Button | `.btn-edit-player` | Table Row | If `canEdit` | Always | click | Opens `#editModal` | Form populated | N/A | `[VERIFIED: players.js:280]` |
| `ELEM-008-06` | "Delete" Button | Button | `.btn-del-player` | Table Row | If `canEdit` | Always | click | Opens `#deleteModal` | Confirm dialog | N/A | `[VERIFIED: players.js:290]` |
| `ELEM-008-07` | "Save Player" | Submit Button| `#add-save-btn` | `#addModal` | Mgr / Admin | Form valid | click | `POST /api/players` | Player row added | Exact API error string | `[VERIFIED: players.html:130]`|
| `ELEM-008-08` | "Save Changes"| Submit Button| `#edit-save-btn` | `#editModal` | Mgr / Admin | Form valid | click | `PUT /api/players/<pid>`| Row updated | Exact API error string | `[VERIFIED: players.html:190]`|
| `ELEM-008-09` | Portrait File Upload| File Input | `#edit-portrait-file`| `#editModal` | Mgr / Admin | File chosen | change | `POST /api/players/<pid>/portrait`| Portrait updated | "Unsupported format" | `[VERIFIED: players.html:175]`|
| `ELEM-008-10` | "Confirm Delete"| Danger Button| `#confirm-del-btn` | `#deleteModal` | Mgr / Admin | Always | click | `DELETE /api/players/<pid>`| Row removed | Exact API error string | `[VERIFIED: players.html:220]`|

---

## PAGE-009: Tournaments & Series Catalogue (`series.html`)

- **File Path:** `series.html`
- **Canonical Route:** `/series` (also `/series.html`, `/tournaments`)
- **Primary Purpose:** Tournaments catalogue and squad management center. Displays bilateral series and multi-team tournaments, participating national teams, and live squad statuses (`Not started`, `Draft`, `Submitted`, `Finalized`).
- **Access & Role Guards:** Authenticated users only. `shell.js:43` redirects unauthenticated visitors to `landing.html`.
- **Role Differences:**
  - `Admin`: Sees "+ Create Series" button; can Edit/Delete series; **cannot select squads** (`canSelectSquad == false`).
  - `Manager`: Sees "Select squad" / "Edit squad" button **only on their own team row** when `t.canSelectSquad == true`. Cannot select rival squads.
  - `Fan`: Read-only. Sees "View squad" buttons for finalized squads.
- **Exact Page Title:** `<title>Cricket Registry | Tournaments & Series</title>`
- **Headings Structure:**
  - `H1`: `Tournaments & Series`
  - `H2`: Subtitle: `International Competitions & Squad Allocations`

### ASCII Layout Sketch (PAGE-009)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [User Avatar] |
+---------------------------------------------------------------------------------------+
|  TOURNAMENTS & SERIES                                      [ + Create Series ] (Admin)|
|  International Competitions & Squad Allocations                                       |
|                                                                                       |
|  SERIES CARDS LIST                                                                    |
|  +----------------------------------------------------------------------------------+ |
|  | [TROPHY] Asia Champions Trophy 2026           [Bilateral]           [ED] [RM]   | |
|  | Enrolled Teams (2):                                                              | |
|  | -------------------------------------------------------------------------------- | |
|  | [CREST] Pakistan Cricket Team  (Your Team)  [ DRAFT BADGE ]  [ Select squad -> ] | |
|  | [CREST] Indian Cricket Team                 [ FINAL BADGE ]  [ View squad ]      | |
|  +----------------------------------------------------------------------------------+ |
|  +----------------------------------------------------------------------------------+ |
|  | [TROPHY] ICC Champions Cup 2026               [Tournament]          [ED] [RM]   | |
|  | Enrolled Teams (4):                                                              | |
|  | -------------------------------------------------------------------------------- | |
|  | [CREST] Australian Cricket Team             [ NOT STARTED ]                      | |
|  | [CREST] South Africa Cricket Team           [ FINAL BADGE ]  [ View squad ]      | |
|  +----------------------------------------------------------------------------------+ |
+---------------------------------------------------------------------------------------+
|  MODAL: #seriesFormModal (Admin Create/Edit Tournament Series)                        |
|  MODAL: #deleteSeriesModal (Admin Confirm Delete Tournament Series)                   |
|  MODAL: #squadSelectModal (Manager Interactive Squad Selection - PAGE-010)            |
|  MODAL: #squadViewModal (Tournament Squad Composition Viewer - PAGE-011)             |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-009 (`series.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-009-01` | "+ Create Series" | Button | `#btn-create-series` | Header | Admin Only | Always | click | Opens `#seriesFormModal` | Modal visible | N/A | `[VERIFIED: series.html:42]` |
| `ELEM-009-02` | "Select squad" | Button | `button.act[data-a="pick"]`| Team Row | Mgr (Own Team)| `canSelectSquad` | click | Opens `#squadSelectModal` | Modal populated | N/A | `[VERIFIED: series.js:2175]` |
| `ELEM-009-03` | "View squad" | Button | `button.fb[data-a="view"]` | Team Row | All Roles | `status == final` | click | Opens `#squadViewModal` | Modal populated | N/A | `[VERIFIED: series.js:2200]` |
| `ELEM-009-04` | "Edit series" (Pencil)| Icon Button | `button.act[data-a="edit"]`| Card Header| Admin Only | Always | click | Opens `#seriesFormModal` | Form populated | N/A | `[VERIFIED: series.js:2310]` |
| `ELEM-009-05` | "Delete series" (Trash)| Icon Button| `button.act[data-a="del"]` | Card Header| Admin Only | Always | click | Opens `#deleteSeriesModal`| Modal visible | N/A | `[VERIFIED: series.js:2320]` |
| `ELEM-009-06` | "Save Tournament" | Submit Button| `#series-submit-btn` | `#seriesFormModal`| Admin Only | Form valid | click | `POST/PUT /api/series`| Series created/saved | Exact API error string | `[VERIFIED: series.html:95]` |
| `ELEM-009-07` | "Confirm Delete Series"| Danger Button| `#btn-confirm-delete-series`| `#deleteSeriesModal`| Admin Only| Always | click | `DELETE /api/series/<id>`| Series removed | Exact API error string | `[VERIFIED: series.html:135]`|

---

## PAGE-010: Manager Squad Selection Modal (`#squadSelectModal`)

- **Host Page:** `series.html` (modal overlay ID `#squadSelectModal`)
- **Primary Purpose:** Interactive split-pane workbench for Team Managers to pick between 11 and 25 contracted players for an enrolled tournament series, validate composition rules, save working drafts, and permanently finalize squad rosters.
- **Access & Role Guards:** Manager only (`role = 'manager'`) on own team row (`canSelectSquad == true`).
- **Exact Modal Title:** `<h2 id="squadSelectTitle">Select Tournament Squad</h2>`

### ASCII Layout Sketch (PAGE-010: #squadSelectModal)

```text
+---------------------------------------------------------------------------------------------------+
|  #squadSelectModal (Zero-Scroll Split Dialog)                                                [X]  |
+---------------------------------------------------+-----------------------------------------------+
|  LEFT PANE: CONTROLS, COMPOSITION & ACTIONS       |  RIGHT PANE: CONTRACTED ROSTER SELECTION     |
|                                                   |                                               |
|  [CREST]  SERIES SQUAD SELECTION                  |  [ Search roster players...                 ] |
|           Pakistan Cricket Team                   |  [ All ]  [ Batsman ]  [ Bowler ]  [ Keeper ] |
|                                                   |                                               |
|  SQUAD STRENGTH SUMMARY BOX                       |  ROSTER PLAYER TILES (Check to select)        |
|  +---------------------------------------------+  |  +-----------------------------------------+  |
|  |  TOTAL SELECTED: [ 15 ] / 25 Max            |  |  | [X] Babar Azam         [BATSMAN]    (+) |  |
|  |  Status: 15 / 11 Minimum (Requirements Met) |  |  | [X] Mohammad Rizwan    [KEEPER]     (+) |  |
|  +---------------------------------------------+  |  | [X] Shaheen Afridi     [BOWLER]     (+) |  |
|                                                   |  | [ ] Naseem Shah        [BOWLER]     (+) |  |
|  ROLE BREAKDOWN COUNTERS                          |  | [X] Shadab Khan        [ALLROUNDER] (+) |  |
|  Keepers: 2 (>=1 required)    Batters: 5          |  | [ ] Fakhar Zaman       [BATSMAN]    (+) |  |
|  All-rounders: 3              Bowlers: 5          |  | ... (25 Contracted Players)             |  |
|                                                   |  +-----------------------------------------+  |
|  [ Save Draft ]           [ Finalize Squad -> ]   |                                               |
+---------------------------------------------------+-----------------------------------------------+
```

### Element Catalogue: PAGE-010 (`#squadSelectModal`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-010-01` | Close Modal (&times;) | Button | `button.squad-select-x` | Header | Manager | Always | click | Closes `#squadSelectModal` | Modal closed | N/A | `[VERIFIED: series.html:160]` |
| `ELEM-010-02` | Team Crest Badge | Image | `#ss-team-crest` | Left Header | Manager | Always | load | Displays official team logo | Crest rendered | Dummy fallback | `[VERIFIED: series.html:165]` |
| `ELEM-010-03` | Selected Count Display| Text Span | `#ss-count-num` | Summary Box | Manager | Always | dynamic | Updates count (e.g. "15") | Real-time counter | "25 Max" warning | `[VERIFIED: series.js:4610]` |
| `ELEM-010-04` | Minimum Requirement Note| Text Span | `#ss-min-note` | Summary Box | Manager | Always | dynamic | Indicates "15 / 11 Min" | Green met state | "Pick min 11" | `[VERIFIED: series.js:4620]` |
| `ELEM-010-05` | Search Roster Input | Search Input | `#ss-search-input` | Right Header | Manager | Always | input | `series.js:filterRoster` | Tiles filtered | "No players" | `[VERIFIED: series.html:195]` |
| `ELEM-010-06` | Player Checkbox / Tile | Checkbox Tile | `.ss-player-tile` | Right Pane | Manager | Not locked | click | Toggles player selection | Checkbox toggled | 25-cap error toast| `[VERIFIED: series.js:5095]` |
| `ELEM-010-07` | "Save Draft" Button | Secondary Btn | `#ss-btn-draft` | Left Footer | Manager | Not locked | click | `PUT /api/series/<id>/squad/own`| "Draft saved" toast | Exact API error | `[VERIFIED: series.js:5180]` |
| `ELEM-010-08` | "Finalize Squad" Button| Primary Btn | `#ss-btn-submit` | Left Footer | Manager | >=11 & >=1 WK | click | `POST /api/series/<id>/squad/own/submit`| "Squad finalized" toast | Exact API error | `[VERIFIED: series.js:5240]` |

---

## PAGE-011: Tournament Squad Composition Viewer (`#squadViewModal`)

- **Host Page:** `series.html` (modal overlay ID `#squadViewModal`)
- **Primary Purpose:** Detailed visual breakdown of a team's finalized tournament squad. Features national team tabs, role count cards, a segmented distribution meter bar ("Squad Mix"), and a responsive grid of certified squad athlete cards.
- **Access & Role Guards:** Authenticated users (`fan`, `manager`, `admin`). Unauthenticated visitors cannot access.
- **Exact Modal Title:** `<h1 id="sv-title"><span id="sv-series-name">Tournament</span> <span class="squad-sub">Squads</span></h1>`

### ASCII Layout Sketch (PAGE-011: #squadViewModal)

```text
+---------------------------------------------------------------------------------------------------+
|  #squadViewModal (Tournament Squads Viewer)                                                  [X]  |
+---------------------------------------------------+-----------------------------------------------+
|  LEFT PANE: SQUAD STRENGTH & COMPOSITION MIX      |  RIGHT PANE: SQUAD ATHLETES CATALOGUE         |
|                                                   |                                               |
|  Asia Champions Trophy 2026                       |  TEAM TABS:                                   |
|  [Bilateral Series]                               |  [ Pakistan Cricket Team ]  [ Indian Cricket ]|
|                                                   |                                               |
|  SQUAD STRENGTH SUMMARY CARD                      |  SEARCH BAR: [ Search squad players...      ] |
|  +---------------------------------------------+  |                                               |
|  |  SQUAD STRENGTH: [ 15 ]                     |  |  SQUAD PLAYERS GRID (15 Athletes)             |
|  |  Status: [ SQUAD READY BADGE ]              |  |  +--------------------+  +------------------+ |
|  +---------------------------------------------+  |  | [O] Babar Azam     |  | [O] Shaheen Afr. | |
|                                                   |  | [BATSMAN]          |  | [BOWLER]         | |
|  SQUAD MIX (Segmented Distribution Meter Bar)     |  | Bat: Right-Hand    |  | Bat: Left-Hand   | |
|  [WK 13%] [BAT 33%] [AR 20%] [BOWL 34%]           |  | Order: Top Order   |  | Order: Tail      | |
|                                                   |  +--------------------+  +------------------+ |
|  DETAILED ROLE COMPOSITION CARDS                  |  +--------------------+  +------------------+ |
|  +---------------------------------------------+  |  | [O] Md Rizwan      |  | [O] Shadab Khan  | |
|  | [*] Wicket-keepers   13%                [2] |  |  | [WICKET-KEEPER]    |  | [ALLROUNDER]     | |
|  | [*] Batters          33%                [5] |  |  | Bat: Right-Hand    |  | Bat: Right-Hand  | |
|  | [*] All-rounders     20%                [3] |  |  +--------------------+  +------------------+ |
|  | [*] Bowlers          34% (Remainder)    [5] |  |                                               |
|  +---------------------------------------------+  |                                               |
+---------------------------------------------------+-----------------------------------------------+
```

### Element Catalogue: PAGE-011 (`#squadViewModal`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-011-01` | Close Dialog (&times;) | Button | `#sv-close` | Top Right | All Roles | Always | click | Closes `#squadViewModal` | Modal closed | N/A | `[VERIFIED: series.html:230]` |
| `ELEM-011-02` | Series Name Header | Heading Span | `#sv-series-name` | Left Header | All Roles | Always | dynamic | Populates series title | Name rendered | N/A | `[VERIFIED: series.html:235]` |
| `ELEM-011-03` | Squad Strength Total | Stat Number | `#sv-stat-total` | Summary Card | All Roles | Always | dynamic | Displays total player count | Number rendered (15)| "0" | `[VERIFIED: series.js:6112]` |
| `ELEM-011-04` | Squad Status Badge | Text Badge | `#sv-stat-badge` | Summary Card | All Roles | Always | dynamic | "Squad Ready" (>=11) | Green badge | Empty/Partial | `[VERIFIED: series.js:6125]` |
| `ELEM-011-05` | Segment: Keeper Meter | Meter Bar Fill | `#sv-seg-wk` | Meter Bar | All Roles | Always | dynamic | Sets `style.width = pWk%` | Bar width adjusted | N/A | `[VERIFIED: series.js:6155]` |
| `ELEM-011-06` | Segment: Batter Meter | Meter Bar Fill | `#sv-seg-bat` | Meter Bar | All Roles | Always | dynamic | Sets `style.width = pBat%` | Bar width adjusted | N/A | `[VERIFIED: series.js:6157]` |
| `ELEM-011-07` | Segment: AllRounder | Meter Bar Fill | `#sv-seg-ar` | Meter Bar | All Roles | Always | dynamic | Sets `style.width = pAr%` | Bar width adjusted | N/A | `[VERIFIED: series.js:6159]` |
| `ELEM-011-08` | Segment: Bowler Meter | Meter Bar Fill | `#sv-seg-bowl` | Meter Bar | All Roles | Always | dynamic | Sets remainder `pBowl%` | Bar width adjusted | N/A | `[VERIFIED: series.js:6161]` |
| `ELEM-011-09` | Role Breakdown Cards | Card Container | `#sv-roles` | Left Pane | All Roles | Always | dynamic | Renders 4 role cards | 4 cards rendered | N/A | `[VERIFIED: series.js:6170]` |
| `ELEM-011-10` | Team Selection Tabs | Tab Buttons | `.sv-team-tab` | Right Header | All Roles | Always | click | Switches active team squad | Active tab style | N/A | `[VERIFIED: series.js:5950]` |
| `ELEM-011-11` | Squad Search Input | Search Input | `#sv-search-input` | Right Header | All Roles | Always | input | `series.js:filterViewSquad`| Grid filtered | "No athletes match"| `[VERIFIED: series.js:6250]`|

---

## PAGE-012: System Administration Console (`admin.html`)

- **File Path:** `admin.html`
- **Canonical Route:** `/admin` (also `/admin.html`, `/console`)
- **Primary Purpose:** Privileged governance console for the Platform Administrator. Manages manager invitation tokens, active/revoked manager accounts, and site branding settings.
- **Access & Role Guards:** System Administrator only (`user.role == 'admin'`). Inline authentication guard redirects non-admins to `index.html` with an alert message [VERIFIED: `admin.html:20-25`].
- **Exact Page Title:** `<title>Cricket Registry | Admin Console</title>`
- **Headings Structure:**
  - `H1`: `System Administration`
  - `H2`: Subtitle: `Manager Governance & System Configuration`

### ASCII Layout Sketch (PAGE-012)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [Admin Capsule]|
+---------------------------------------------------------------------------------------+
|  SYSTEM ADMINISTRATION                                                                |
|  Manager Governance & System Configuration                                            |
|                                                                                       |
|  ADMIN TABS NAVIGATION                                                                |
|  [ Tab 1: Manager Invitations (3) ]  [ Tab 2: Active Managers (4) ]  [ Tab 3: Branding]|
|                                                                                       |
|  TAB 1 CONTENT: MANAGER INVITATIONS                                                   |
|  +----------------------------------------------------------------------------------+ |
|  | ISSUE NEW INVITATION TOKEN                                                       | |
|  | National Team: [ Pakistan Cricket Team v ]   Manager Email: [ mgr@pakistan.com ] | |
|  | [ Generate Invitation Token -> ]                                                 | |
|  |                                                                                  | |
|  | OPEN & HISTORICAL INVITATIONS TABLE                                              | |
|  | +----+----------------------+-------------------+------------+-----------------+ | |
|  | | ID | TEAM                 | EMAIL             | STATUS     | ACTION          | | |
|  | +----+----------------------+-------------------+------------+-----------------+ | |
|  | | 97 | Bangladesh Cricket   | manager@ban.com   | [ OPEN ]   | [REVOKE TOKEN]  | | |
|  | | 39 | England Cricket Team | manager@england   | [ USED ]   | -               | | |
|  | +----+----------------------+-------------------+------------+-----------------+ | |
|  +----------------------------------------------------------------------------------+ |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-012 (`admin.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-012-01` | "Manager Invitations" Tab | Button Tab | `#tab-invites` | Tab Bar | Admin Only | Always | click | Activates Invitations view | Tab highlighted | N/A | `[VERIFIED: admin.html:85]` |
| `ELEM-012-02` | "Active Managers" Tab | Button Tab | `#tab-managers` | Tab Bar | Admin Only | Always | click | Activates Managers view | Tab highlighted | N/A | `[VERIFIED: admin.html:90]` |
| `ELEM-012-03` | "Site Branding" Tab | Button Tab | `#tab-branding` | Tab Bar | Admin Only | Always | click | Activates Branding view | Tab highlighted | N/A | `[VERIFIED: admin.html:95]` |
| `ELEM-012-04` | Invite Team Dropdown | Select | `#invite-team` | Tab 1 Form | Admin Only | Always | change | Form binding | Value captured | "Team required" | `[VERIFIED: admin.html:120]` |
| `ELEM-012-05` | Invite Email Input | Email Input | `#invite-email` | Tab 1 Form | Admin Only | Always | input | Form binding | Value captured | "Invalid email" | `[VERIFIED: admin.html:125]` |
| `ELEM-012-06` | "Generate Token" Button| Submit Button| `#btn-send-invite` | Tab 1 Form | Admin Only | Form valid | click | `POST /api/admin/managers/invite`| Token dialog shown | "Team already has..." | `[VERIFIED: admin.html:135]` |
| `ELEM-012-07` | Revoke Invite Button | Danger Button | `.btn-revoke-invite` | Tab 1 Table | Admin Only | Token open | click | `DELETE /api/admin/invitations/<id>`| Token marked revoked| "Could not revoke" | `[VERIFIED: admin.html:245]` |
| `ELEM-012-08` | Revoke Manager Button| Danger Button | `.btn-revoke-mgr` | Tab 2 Table | Admin Only | Active mgr | click | `POST /api/admin/managers/<id>/revoke`| Mgr status revoked | Error toast | `[VERIFIED: admin.html:310]` |
| `ELEM-012-09` | Reinstate Manager Btn| Secondary Btn| `.btn-reinstate-mgr`| Tab 2 Table | Admin Only | Revoked mgr | click | `POST /api/admin/managers/<id>/reinstate`| Mgr status active | Error toast | `[VERIFIED: admin.html:315]` |
| `ELEM-012-10` | Delete Manager Button| Danger Button | `.btn-del-mgr` | Tab 2 Table | Admin Only | Always | click | `DELETE /api/admin/managers/<id>`| Row removed | Error toast | `[VERIFIED: admin.html:320]` |
| `ELEM-012-11` | Site Name Input | Text Input | `#site-name-input` | Tab 3 Form | Admin Only | Always | input | Form binding | Value captured | N/A | `[VERIFIED: admin.html:390]` |
| `ELEM-012-12` | Save Branding Button | Primary Button| `#btn-save-branding`| Tab 3 Form | Admin Only | Form changed | click | `PUT /api/admin/settings` | "Settings updated" | Error toast | `[VERIFIED: admin.html:420]` |

---

## PAGE-013: User Profile & Security Settings (`profile.html`)

- **File Path:** `profile.html`
- **Canonical Route:** `/profile` (also `/profile.html`, `/settings`)
- **Primary Purpose:** Account self-management interface allowing authenticated users of any role to update their full name, change contact email, upload or remove a profile avatar photo, and update account password.
- **Access & Role Guards:** Authenticated users only. Inline auth guard redirects unauthenticated visitors to `login.html` [VERIFIED: `profile.html:22`].
- **Exact Page Title:** `<title>Cricket Registry | Profile & Settings</title>`
- **Headings Structure:**
  - `H1`: `User Profile`
  - `H2`: `Personal Details`, `Profile Avatar`, `Security & Password`

### ASCII Layout Sketch (PAGE-013)

```text
+---------------------------------------------------------------------------------------+
|  [LOGO] CricketStats Pro      Dashboard   Teams   Players   Tournaments   [User Avatar] |
+---------------------------------------------------------------------------------------+
|  USER PROFILE & SETTINGS                                                              |
|                                                                                       |
|  SECTION 1: PERSONAL DETAILS                                                          |
|  Full Name:      [ Saim Farooq                                   ]                    |
|  Email Address:  [ sflegend43@gmail.com                          ]                    |
|  Assigned Role:  [ Fan (Read-Only)                             ] [LOCKED / READONLY]  |
|  [ Save Changes ]                                                                     |
|                                                                                       |
|  SECTION 2: PROFILE AVATAR                                                            |
|  [ CURRENT AVATAR PIC ]   [ Upload New Avatar ]   [ Remove Avatar ]                   |
|                           (JPG, PNG, WEBP, max 3 MB)                                  |
|                                                                                       |
|  SECTION 3: CHANGE PASSWORD                                                           |
|  Current Password: [ ******************** ]                                           |
|  New Password:     [ ******************** ] (8-128 characters)                        |
|  Confirm Password: [ ******************** ]                                           |
|  [ Update Password ]                                                                  |
+---------------------------------------------------------------------------------------+
```

### Element Catalogue: PAGE-013 (`profile.html`)

| ELEM ID | Element Label | Type | DOM ID / Selector | Location | Visible To | Enabled When | Event | Handler / API | Success Feedback | Error Feedback | Status & Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ELEM-013-01` | Full Name Input | Text Input | `#prof-fullname` | Personal Box | All Roles | Always | input | Form binding | Value captured | "Name required" | `[VERIFIED: profile.html:50]` |
| `ELEM-013-02` | Email Address Input | Email Input | `#prof-email` | Personal Box | All Roles | Always | input | Form binding | Value captured | "Invalid email" | `[VERIFIED: profile.html:58]` |
| `ELEM-013-03` | Save Profile Button | Submit Button| `#prof-save-btn` | Personal Box | All Roles | Form changed | click | `PUT /api/me` | "Profile updated" toast| "Email in use (409)" | `[VERIFIED: profile.html:65]` |
| `ELEM-013-04` | Upload Avatar Button | File Input | `#avatar-file` | Avatar Box | All Roles | File selected| change | `POST /api/me/avatar` | Avatar refreshed | "Max 3 MB / Bad format"| `[VERIFIED: profile.html:95]` |
| `ELEM-013-05` | Remove Avatar Button | Danger Button| `#avatar-del-btn` | Avatar Box | All Roles | Has avatar | click | `DELETE /api/me/avatar`| Avatar cleared | Error toast | `[VERIFIED: profile.html:105]`|
| `ELEM-013-06` | Current Password | Password Input| `#old-password` | Password Box | All Roles | Always | input | Form binding | Value captured | "Enter current password"| `[VERIFIED: profile.html:130]`|
| `ELEM-013-07` | New Password Input | Password Input| `#new-password` | Password Box | All Roles | Always | input | Form binding | Value captured | "8 to 128 characters" | `[VERIFIED: profile.html:138]`|
| `ELEM-013-08` | Update Password Btn | Submit Button| `#pw-update-btn` | Password Box | All Roles | Form valid | click | `PUT /api/me/password` | "Password updated" | "Incorrect current pw" | `[VERIFIED: profile.html:150]`|

---

## 6.14 Global UI Subsystems & Interactive Behaviors

### 1. Flash Toast Messaging System (`shell.js:24-40`)
- **DOM Container:** Dynamically created `<div id="flash-container" role="status" aria-live="polite"></div>`.
- **Styling:** Floating notification pill appearing fixed at bottom-center of viewport.
- **Variants:** Default dark pill (`.flash`) for success/information; red accent pill (`.flash.flash-error`) for errors.
- **Duration:** Automatically unmounts and removes itself from the DOM after 3,500 milliseconds (`setTimeout(..., 3500)`).

### 2. Password Reveal Toggles (`[data-toggle-password]`)
- Rendered on `login.html`, `signup.html`, `register-manager.html`, and `profile.html`.
- Controlled via button with SVG icons `.lg-eye-on` and `.lg-eye-off`.
- Clicking flips input between `type="password"` and `type="text"`, toggles `aria-pressed`, and updates `aria-label` to "Show password" / "Hide password".

### 3. Modal Backdrop Dismissal & Keyboard Accessibility
- All modals (`#addTeamModal`, `#playerCardModal`, `#squadSelectModal`, `#squadViewModal`, etc.) implement standard keyboard accessibility:
  - Pressing `Escape` key immediately closes the topmost active modal dialog [VERIFIED: `series.js:2850`, `teams.js:125`].
  - Clicking the dark background overlay outside the dialog window closes the modal.
  - Dialogs declare `role="dialog"` and `aria-modal="true"`.
