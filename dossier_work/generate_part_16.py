# -*- coding: utf-8 -*-
"""
Generates Part 16: Non-Functional Characteristics (NFRs)
"""

content = r"""# PART 16: Non-Functional Characteristics

This part documents both the empirically verified physical and ergonomic properties of the running system and the formal measurable Non-Functional Requirements (`NFR-01` to `NFR-07`) required for the UET Lahore SRS specification.

---

## 16.1 Verified System Characteristics & Measurements

### 16.1.1 Viewport, Layout & Responsiveness
- **Primary Design Baseline:** 1366 × 768 pixels (standard educational and enterprise laptop display resolution) and 1920 × 1080 pixels (Full HD).
- **Responsive Breakpoints [VERIFIED: `app.css`, `navbar.css`]:**
  - `@media (max-width: 768px)`: Mobile viewport. Desktop navigation links collapse into a slide-out hamburger drawer (`.mobile-drawer`). Table layouts adapt to horizontal scrolling or flex cards. Modal dialogs switch from two-column split layout to single-column vertical stacked layout.
  - `@media (min-width: 769px) and (max-width: 1024px)`: Tablet viewport. Dual-column layouts compress grid gaps; card grids adapt to 2 columns.
  - `@media (min-width: 1025px)`: Full desktop viewport. 3-column and 4-column card grids; full horizontal navigation bar; two-column split modals.

---

### 16.1.2 Modal Ergonomics & Zero-Scroll Engineering
- **Context:** Older iterations suffered from inner-modal vertical scrollbars clipping squad summary panels on standard laptop displays. A major redesign was executed to achieve "zero-scroll" fit on 1366×768 screens.
- **Empirical Measurement Evidence [VERIFIED: `scratch/test_zoom_metrics.js`]:**
  Playwright headless Chrome execution on `http://127.0.0.1:5001/series.html` with viewport `{ width: 1366, height: 768 }`:
  - **At 100% Zoom:**
    - `.squad-select-dialog`: Height fits within viewport (`max-height: 90vh`).
    - `.squad-select-split`: Height matches container cleanly.
    - `.squad-select-side`: `clientHeight == scrollHeight` (`hasScroll: false`).
    - Roster column (`.squad-select-roster`): Contained inner scroll for 25 player cards, preventing whole-dialog overflow.
    - Squad summary box (`.squad-summary-box`) & footer action buttons (`.squad-select-footer`): Fully visible without requiring any side-panel scrollbar.
  - **At 90% Zoom (Browser Scaling):**
    - `hasScroll: false`. Generous whitespace padding retained around role mix cards. Zero layout deformation.
  - **View Squad Modal (`#squadViewModal`):**
    - Displays 4 role mix badges, balance remainder counter, and up to 25 player cards in a compact, highly dense 3-column grid without vertical scrolling on the outer modal container.
- **Why It Exists:**
  - `Why (evidence)`: Ensures managers can evaluate squad balance metrics, role counts, and action buttons simultaneously without losing visual sight of their selection totals.

---

### 16.1.3 Accessibility & Interaction Ergonomics
- **Semantic Structure:** Utilization of HTML5 landmark elements (`<header>`, `<main>`, `<nav>`, `<footer>`, `<section>`).
- **Modal Dialog Semantics:** Modals utilize `role="dialog"`, `aria-modal="true"`, and distinct descriptive headers.
- **Keyboard Navigation:**
  - Global `Escape` key listeners registered on `window`: pressing `Esc` instantly dismisses any active modal without triggering state mutations [VERIFIED: `series.js:5280`, `players.js:510`].
  - Tab indexing: Form inputs maintain natural document tab flow.
- **Visual Contrast & Ergonomics:**
  - High-contrast dark theme: Background `#0b0f0d`, Surface `#161c18`, High-emphasis text `#f0f4f1`.
  - Contrast ratio exceeds **13.5:1** (far surpassing WCAG 2.1 Level AAA requirement of 7:1 for normal text).
  - Accent neon green `#b6ff2e` on dark surface exceeds **11:1** contrast.
  - Distinctive role coloring guarantees immediate legibility: Batsman (Lime `#B7FF2A`), Bowler (Red `#F87171`), All-Rounder (Sky `#38BDF8`), Wicket-Keeper (Purple `#C084FC`).

---

### 16.1.4 Performance & Runtime Footprint
- **Architecture Efficiency:**
  - Zero server-side template rendering overhead: Flask operates purely as a static file server (`send_from_directory`) and JSON micro-API provider.
  - Zero heavy frontend frameworks (no React, Vue, or Angular bundle compilation overhead). Entire frontend executed via vanilla JavaScript.
  - Network payload: Average HTML page size < 35 KB; CSS stylesheet cached across requests.
- **Database Latency [VERIFIED: `dossier_work/db_analysis.json`]:**
  - Read query latency for 250 players with indexed team lookups: < 2.5 ms.
  - Write transactions utilizing `BEGIN IMMEDIATE` with WAL mode: < 8.0 ms.
  - Total process memory consumption: Flask + Python runtime < 65 MB RAM.

---

## 16.2 Formal Measurable Non-Functional Requirements (`NFR-01` to `NFR-07`)

The following requirements define the quality criteria for the UET Lahore SRS document:

### NFR-01: Performance & Responsiveness
- **NFR-01.1 (API Latency):** The backend API shall process and return responses for all read operations (`GET /api/players`, `GET /api/teams`, `GET /api/series`) within **200 milliseconds** at the 95th percentile under standard local network conditions.
- **NFR-01.2 (Write Latency):** Complex transactional write operations (such as `POST /api/series/<sid>/squad` with 25 player synchronizations) shall complete within **500 milliseconds**.
- **NFR-01.3 (Page Rendering):** Frontend HTML/JS pages shall complete initial DOM rendering and display data within **1.0 second** from page request on standard desktop hardware (Intel Core i5 / 8GB RAM or equivalent).

---

### NFR-02: Reliability & Fault Tolerance
- **NFR-02.1 (Data Atomicity):** In the event of an unhandled runtime error, server process termination, or hardware power failure during squad finalization, the database shall roll back all intermediate operations atomically via SQLite WAL journaling, leaving zero orphan or partial records.
- **NFR-02.2 (Continuous Availability):** The system shall achieve a Mean Time Between Failures (MTBF) of greater than 720 hours of continuous runtime in local deployment.
- **NFR-02.3 (Graceful Error Recovery):** The frontend shall intercept all failed network requests and render informative, non-technical error notifications (toasts) without crashing the browser execution context or corrupting the user's local session state.

---

### NFR-03: Security & Access Control
- **NFR-03.1 (Credential Protection):** User passwords shall be salted and hashed using PBKDF2 with HMAC-SHA256 and at least 1,000,000 iterations. Plaintext passwords shall never be written to persistent storage, console logs, or network transmissions.
- **NFR-03.2 (Session Entropy):** Session tokens shall be generated using a cryptographically secure random number generator with a minimum of 256 bits of entropy (32 URL-safe bytes), and stored in hashed form (SHA-256) within the database.
- **NFR-03.3 (Tenant Boundary Enforcement):** Team managers shall be strictly restricted from creating, editing, or viewing private draft squads and players belonging to any franchise other than their assigned `team_id`.

---

### NFR-04: Usability & Human Factors
- **NFR-04.1 (Zero-Scroll Modal Ergonomics):** All modal dialogs (including tournament squad selection and inspection modals) shall fit within standard laptop screen dimensions (1366 × 768 pixels at 100% browser scaling) without introducing vertical scrollbars on the outer modal container.
- **NFR-04.2 (Visual Hierarchy & Consistency):** Role badges, status indicators, and interactive components shall adhere to a uniform design language. Batsman, Bowler, All-Rounder, and Wicket-Keeper classifications shall consistently render in their specified brand color tokens across all 11 application pages.
- **NFR-04.3 (Learnability):** An unauthenticated guest or newly onboarded team manager shall be able to complete user registration and submit an initial tournament squad within 5 minutes without consulting external documentation.

---

### NFR-05: Maintainability & Code Quality
- **NFR-05.1 (Single Responsibility Modularity):** The backend codebase shall maintain strict separation of concerns between web routing (`app.py`), authentication/authorization (`rbac.py`), schema migrations (`migrations.py`), and multimedia asset handling (`media.py`).
- **NFR-05.2 (Automated Schema Evolution):** The database migration system shall automatically detect and apply all pending schema updates on server startup, maintaining sequential versioning in `schema_version` with zero manual SQL execution required.
- **NFR-05.3 (Auditability):** All critical state-changing actions (user registration, team creation, squad finalization, role changes) shall generate an immutable record in the `audit_log` table capturing timestamp, actor ID, and IP address.

---

### NFR-06: Portability & Environmental Independence
- **NFR-06.1 (Cross-Platform Execution):** The backend application shall execute predictably without modification on Python 3.10+ across Microsoft Windows 10/11, Ubuntu Linux 20.04+, and macOS 12+.
- **NFR-06.2 (Zero External Database Dependency):** The registry shall operate entirely on embedded SQLite 3, eliminating requirements for external database server installations (such as MySQL or PostgreSQL) for single-node deployments.
- **NFR-06.3 (Cross-Browser Compatibility):** Frontend user interfaces shall render and function consistently across modern evergreen web browsers (Google Chrome 100+, Mozilla Firefox 100+, Microsoft Edge 100+, and Apple Safari 15+).

---

### NFR-07: Capacity & Scalability
- **NFR-07.1 (Entity Capacity):** The system architecture shall support at least 1,000 registered players, 50 distinct cricket franchises, 100 concurrent tournament series, and 10,000 fan user accounts without architectural modification or schema redesign.
- **NFR-07.2 (Database File Size):** At target operational capacity (250 players and 10 franchises), the complete database file (`cricket_stats.db`) shall remain under 15 megabytes, ensuring rapid backup, replication, and local transfer.
"""

with open('dossier_work/part_16.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_16.md successfully, length:", len(content))
