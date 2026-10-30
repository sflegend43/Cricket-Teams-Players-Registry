# PART 5: Navigation and Routes

## 5.1 Page Routes and URL Aliases Directory

Flask explicitly routes URLs to physical static HTML files located in the repository root using `send_from_directory()`.

| Canonical Route | URL Aliases | Source HTML File | Auth Requirement | Guard Mechanism | Destination if Unauthorized |
|---|---|---|---|---|---|
| `/` | `None` | `landing.html` | Public Guest | None | Root landing showcase |
| `/landing` | `/landing.html` | `landing.html` | Public Guest | None | Public landing |
| `/login` | `/login.html` | `login.html` | Public Guest | None | Login interface |
| `/signup` | `/signup.html` | `signup.html` | Public Guest | None | Fan signup interface |
| `/register-manager` | `/register-manager.html` | `register-manager.html` | Public (Requires `?token=`) | Inline token check | Stays on page with error message |
| `/index` | `/index.html`, `/dashboard` | `index.html` | Authenticated (`fan`, `manager`, `admin`) | `shell.js:43` | Redirects to `landing.html` |
| `/teams` | `/teams.html` | `teams.html` | Authenticated (`fan`, `manager`, `admin`) | `shell.js:43` | Redirects to `landing.html` |
| `/roster` | `/roster.html` | `roster.html` | Authenticated (`fan`, `manager`, `admin`) | `shell.js:43` | Redirects to `landing.html` |
| `/players` | `/players.html` | `players.html` | Authenticated (`fan`, `manager`, `admin`) | `shell.js:43` | Redirects to `landing.html` |
| `/series` | `/series.html`, `/tournaments`| `series.html` | Authenticated (`fan`, `manager`, `admin`) | `shell.js:43` | Redirects to `landing.html` |
| `/admin` | `/admin.html`, `/console` | `admin.html` | Admin Only (`admin`) | Inline JS check | Alerts & Redirects to `index.html` |
| `/profile` | `/profile.html`, `/settings` | `profile.html` | Authenticated (`fan`, `manager`, `admin`) | Inline JS check | Redirects to `login.html` |

---

## 5.2 Navigation Architecture & Role-Based Navbars

The top navigation header is dynamically constructed on the client side by `navbar.js` and rendered inside the placeholder `<div id="app-header"></div>`. It adapts dynamically based on authentication state and user role [VERIFIED: `navbar.js:60-120`].

### 1. Unauthenticated Visitor (Guest)
- **Brand Lockup:** Logo crest + Site Name (`CricketStats Pro`). Clicking brand navigates to `landing.html`.
- **Primary Links:**
  - `Home`: Target `landing.html`
  - `Features`: Target `landing.html#features`
  - `Contact`: Target `landing.html#contact` (opens `#contactModal`)
- **Right CTA Actions:**
  - `Log in`: Target `login.html` (secondary button)
  - `Register`: Target `signup.html` (primary high-contrast pill button)

### 2. Authenticated Cricket Fan (`role = 'fan'`)
- **Brand Lockup:** Clicking brand navigates to `index.html`.
- **Primary Links:**
  - `Dashboard`: Target `index.html`
  - `Teams`: Target `teams.html`
  - `Players`: Target `players.html`
  - `Tournaments`: Target `series.html`
- **Right Profile Capsule:**
  - Displays user avatar (or default initials circle) + Fullname.
  - Clicking opens user dropdown menu:
    - `Profile & Settings`: Target `profile.html`
    - `Log out`: Clears `cricketToken` and `cricketUser` from `localStorage`, redirects to `login.html`.

### 3. Authenticated Team Manager (`role = 'manager'`)
- **Brand Lockup:** Clicking brand navigates to `index.html`.
- **Primary Links:**
  - `Dashboard`: Target `index.html`
  - `My Team`: Target `roster.html?team=<user.teamName>` (falls back to `'roster.html?team=Pakistan%20Cricket%20Team'` if missing).
  - `Teams`: Target `teams.html`
  - `Players`: Target `players.html`
  - `Tournaments`: Target `series.html` (where manager can select squads for own team).
- **Right Profile Capsule:**
  - Displays avatar + Fullname + Team Badge.
  - Dropdown: `Profile & Settings` (`profile.html`), `Log out` (`login.html`).

### 4. Authenticated System Administrator (`role = 'admin'`)
- **Brand Lockup:** Clicking brand navigates to `index.html`.
- **Primary Links:**
  - `Dashboard`: Target `index.html`
  - `Teams`: Target `teams.html` (displays Add/Edit/Delete team buttons).
  - `Players`: Target `players.html` (displays Add/Edit/Delete player buttons).
  - `Tournaments`: Target `series.html` (displays Create/Edit/Delete series buttons; squad selection buttons are hidden).
  - `Admin Console`: Target `admin.html` (exclusive link to manage invitations, managers, and branding).
- **Right Profile Capsule:**
  - Displays avatar + Fullname + "ADMIN" tag.
  - Dropdown: `Profile & Settings` (`profile.html`), `Log out` (`login.html`).

---

## 5.3 Mobile Navigation Drawer

For viewports under 768px wide (`navbar.css:210`), the desktop horizontal capsule links collapse into a floating circular hamburger toggle button (`#nav-toggle`, `aria-label="Toggle navigation menu"`).

- **Drawer DOM Container:** `<div class="nav-drawer" id="nav-drawer" aria-hidden="true">`
- **Interaction Behavior:**
  - Clicking `#nav-toggle` sets `aria-expanded="true"` and slides the drawer down from beneath the header.
  - Pressing `Escape` key immediately closes the drawer and restores focus to `#nav-toggle` [VERIFIED: `navbar.js:185`].
  - Clicking any navigation link inside the drawer automatically collapses the drawer.
- **Drawer Contents:** Vertically stacked list of the active role's links followed by user profile summary and a high-contrast `Log out` action.

---

## 5.4 Query Parameters Specifications

| Query Parameter | Target Page | Permitted Values | Functionality & Side Effects |
|---|---|---|---|
| `?team=<TeamName>` | `roster.html` | URL-encoded team name (e.g. `Pakistan%20Cricket%20Team`) | Fetches and displays the official roster of the specified team. If omitted, `roster.js` defaults to loading the first team alphabetically from `/api/teams`. |
| `?token=<TokenString>`| `register-manager.html` | 43-character URL-safe invitation token | Automatically validates token via `GET /api/invitations/<token>` on page load. If valid, populates locked Team Name and Email inputs. If invalid/expired, displays error banner and disables form submission. |
| `?search=<String>` | `players.html` | Search query string | Automatically filters player table by name match. |
| `?role=<Role>` | `players.html` | `Batsman`, `Bowler`, `AllRounder`, `WicketKeeper` | Automatically activates the corresponding role filter pill on initial render. |

---

## 5.5 State Transitions & Navigation Flow Diagram

```mermaid
flowchart TD
    GuestStart([Unauthenticated Guest]) -->|Visits domain root| Landing[landing.html]
    GuestStart -->|Clicks 'Log in'| Login[login.html]
    GuestStart -->|Clicks 'Register'| Signup[signup.html]
    GuestStart -->|Clicks invitation link| RegMgr[register-manager.html?token=...]

    Signup -->|POST /api/register (200)| Login
    RegMgr -->|POST /api/register/manager (201)| Index[index.html (Dashboard)]

    Login -->|POST /api/login (200)| Index

    subgraph AuthenticatedWorkspace["Authenticated Experience (shell.js Protected)"]
        Index -->|Click 'Teams'| Teams[teams.html]
        Index -->|Click 'Players'| Players[players.html]
        Index -->|Click 'Tournaments'| Series[series.html]
        Index -->|Click 'Profile'| Profile[profile.html]

        Teams -->|Click 'View Roster'| Roster[roster.html?team=...]
        Roster -->|Click 'View Player'| PlayerCard[#playerCardModal]

        Series -->|Manager: Click 'Select squad'| SquadSelect[#squadSelectModal]
        Series -->|Any Role: Click 'View squad'| SquadView[#squadViewModal]

        subgraph AdminOnlyArea["Admin Privileges"]
            Index -->|Admin: Click 'Admin Console'| Admin[admin.html]
            Admin -->|Tab 1: Issue Invite| InvModal[#inviteModal]
            Admin -->|Tab 2: Revoke/Reinstate| MgrAction[Manager CRUD]
            Admin -->|Tab 3: Branding| BrandAction[Logo & Site Name]
            Teams -->|Admin Only: Add/Edit/Delete| TeamCRUD[#addTeamModal / #editTeamModal]
            Players -->|Admin Only: Add/Delete| PlayerCRUD[#addModal / #deleteModal]
            Series -->|Admin Only: Create/Delete| SeriesCRUD[#seriesFormModal / #deleteSeriesModal]
        end
    end

    AuthenticatedWorkspace -->|Clicks 'Log out'| LogoutAction[auth.logout()]
    LogoutAction -->|Clears localStorage| Login
    AuthenticatedWorkspace -.->|Session Expired / Tampered| Landing
```
