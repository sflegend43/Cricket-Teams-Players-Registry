# Design System — CricketStats Pro

## 1. Theme

Dark UI throughout. Deep matte backgrounds with high-contrast accent colors. Glass-morphism card style with backdrop blur. Stadium photo background at low opacity behind all pages.

## 2. Color Tokens (CSS Custom Properties)

| Token | Value | Usage |
|-------|-------|-------|
| `--bg-dark` | `#020802` | Page background |
| `--bg-surface` | `#050c05` | Surface elements |
| `--card-bg` | `rgba(15,23,42,0.4)` | Glass card backgrounds |
| `--card-border` | `rgba(56,189,248,0.15)` | Card borders |
| `--text` | `#f8fafc` | Primary text |
| `--text-muted` | `#94a3b8` | Secondary/muted text |
| `--primary` | `#0ea5e9` | Primary accent (sky blue) |
| `--primary-light` | `#38bdf8` | Lighter primary |
| `--primary-dark` | `#0369a1` | Darker primary |
| `--gold` | `#fbbf24` | Gold accents |
| `--gold-bright` | `#fcd34d` | Bright gold |
| `--gold-dark` | `#f59e0b` | Dark gold |
| `--neon-green` | `#00ff87` | Success, runs, wins |
| `--red-ball` | `#ef4444` | Danger, wickets |
| `--red-ball-light` | `#f87171` | Light danger |
| `--success` | `#22c55e` | Positive actions |
| `--danger` | `#ef4444` | Negative actions |
| `--flame` | `#ff4500` | Flame accent |
| `--flame-light` | `#ffa500` | Flame light |
| `--neon-blue` | `#38bdf8` | Neon blue accent |
| `--neon-gold` | `#ffd700` | Neon gold accent |

### Gradients

| Token | Value | Usage |
|-------|-------|-------|
| `--gradient-main` | `linear-gradient(135deg, #0ea5e9, #fbbf24)` | Primary buttons, headings, top accent bars |
| `--gradient-gold` | `linear-gradient(135deg, #fbbf24, #f59e0b)` | Gold elements |
| `--gradient-green` | `linear-gradient(135deg, #22c55e, #16a34a)` | Green elements |
| `--gradient-cyber` | `linear-gradient(135deg, #38bdf8, #818cf8)` | Cyber/blue elements |
| `--gradient-red` | `linear-gradient(135deg, #ef4444, #b91c1c)` | Red elements |
| `--gradient-flame` | `linear-gradient(135deg, #ff4500, #ffa500)` | Flame elements |

### Layout Tokens

| Token | Value | Usage |
|-------|-------|-------|
| `--radius-card` | `16px` | Card border-radius |
| `--radius-input` | `8px` | Input border-radius |
| `--transition` | `all 0.3s cubic-bezier(0.4,0,0.2,1)` | Global transition |

## 3. Typography

| Font | Weights | Usage |
|------|---------|-------|
| **Poppins** | 300, 400, 500, 600, 700, 800 | Body text, UI elements, badges, tables |
| **Orbitron** | 400, 500, 700, 900 | Headings, scores, stat numbers, profile names |

### Font Sizes (site-wide overrides)

| Element | Size | Font |
|---------|------|------|
| `h1` / `.page-hero-title` | `clamp(1.35rem, 2.6vw, 1.85rem)` | Orbitron |
| `h3` | `1.15rem` | Orbitron |
| `table th` | `0.82rem` | Poppins |
| `table td` | `1rem` | Poppins |
| `.nav-link` | `0.95rem` | Poppins |
| All buttons | `0.95rem` | Poppins |
| All form inputs | `1rem` | Poppins |

## 4. Global Components

### Stadium Background
- Fixed full-screen background image `stadium_bg.png` with low opacity
- Overlaid by a vignette gradient (`body::before`) for depth
- `.stadium-bg-overlay` class on every page body

### Container
- Max-width: `1380px`, centered, padding `2rem 2.5rem`

### Glass Card (`.glass-card`)
```css
background: rgba(15,23,42,0.4);
border: 1px solid rgba(56,189,248,0.15);
border-radius: 16px;
backdrop-filter: blur(20px);
padding: 1.8rem;
```
- Has a `::before` top accent bar (gradient-main, 2px, 70% opacity)
- Hover: border-color brightens, translates up 2px

### Glow Box (`.glow-box`)
- Subtle green/cyan glow: `box-shadow: 0 0 14px rgba(34,197,94,0.12), 0 0 4px rgba(56,189,248,0.08)`
- Green border: `1px solid rgba(34,197,94,0.18)`
- Hover: glow intensifies, border brightens

### Page Hero (`.page-hero`)
- Flex row with space-between, wraps on mobile
- Background: radial gradients over `rgba(8,16,12,0.72)`
- Border: `1px solid rgba(56,189,248,0.16)`
- Title: gradient text (sky → gold)
- Actions go in `.page-hero-actions` div

### Section Head (`.section-head`)
- Flex row: `justify-content: space-between; align-items: center`
- Used inside glass cards with h3 + badge/chip

### Muted Chip (`.muted-chip`)
- Pill badge: `background: rgba(148,163,184,0.12)`, `border-radius: 999px`
- Used for counts next to section headings

## 5. Navigation

### Two-Tier Header
- **Row 1 (`.nav-top`)**: Logo (🏏 CRICKETSTATS PRO) | AI Insight Pill | User avatar + Welcome + Sign Out
- **Row 2 (`.nav-bottom`)**: 8 centered nav links with emoji icons

### Nav Links
- Active link highlighted via `.active` class
- Links: Dashboard, Tournament, Matches, Players, Teams, Rankings, Records, AI Stats

### Auto-Hide on Scroll
- `.nav-hidden`: `transform: translateY(-105%); opacity: 0`
- Hides on scroll down past 60px, shows on scroll up

### Scroll-to-Top Button
- Fixed bottom-right, appears after scrolling past threshold
- `requestAnimationFrame` for performance

## 6. Buttons

| Class | Style | Usage |
|-------|-------|-------|
| `.btn-submit` / `.btn` / `.btn-primary` | `width: 100%`, gradient-main background, white text, `0.9rem` padding, `box-shadow: 0 4px 20px rgba(22,163,74,0.4)` | Primary actions (full-width by default) |
| `.btn-inline` | `width: auto`, `0.6rem 1.3rem` padding, inline-flex | Header action buttons (not full-width) |
| `.btn-cancel` | Red-tinted glass, `flex: 1` | Cancel/destructive actions |
| `.btn-sm` | `width: auto`, `0.35rem 0.9rem` padding, `0.78rem` font | Small inline buttons |
| `.btn-view` | Green-tinted glass, `display: inline-block` | View/navigate links |
| `.btn-edit` | Gold-tinted glass | Edit actions |
| `.btn-delete` | Red-tinted glass | Delete actions |
| `.filter-btn` | `0.45rem 1.1rem` padding, green-tinted glass, rounded `10px` | Filter/tab toggles |
| `.filter-btn.active` | Brighter green, green glow | Active filter state |

## 7. Forms

### Form Groups
- `.form-group`: `margin-bottom: 1.2rem`
- Labels: `0.8rem`, muted color, `font-weight: 600`, uppercase

### Inputs
- Inside `.glass-card`: green-tinted glass `rgba(22,163,74,0.06)`, green border
- `.form-input` (standalone): same green-tinted glass styling
- Global `select` elements: dark background `rgba(8,16,12,0.72)`, dark options `#0a150a`
- Focus: brighter border, green box-shadow ring

### Select Option Styling
- Options: `background: #0a150a`, `color: var(--text)`
- Checked: `background: rgba(34,197,94,0.18)`, `color: var(--neon-green)`
- Multi-select: dark background, checked items highlighted green

## 8. Tables

- Width: `100%`, collapsed borders
- Header row: `rgba(255,255,255,0.03)` background, muted uppercase text
- Rows: bottom border `rgba(255,255,255,0.05)`, hover `rgba(255,255,255,0.03)`
- Sticky thead inside `.table-scroll` containers
- `.table-scroll`: `overflow-x: auto`, `border-radius: 12px`, `border: 1px solid rgba(255,255,255,0.05)`

## 9. Badges

| Class | Background | Text Color | Border | Usage |
|-------|-----------|-----------|--------|-------|
| `.badge-batsman` | `rgba(22,163,74,0.2)` | `#4ade80` | Green | Batsman role |
| `.badge-bowler` | `rgba(220,38,38,0.15)` | `#f87171` | Red | Bowler role |
| `.badge-allrounder` | `rgba(251,191,36,0.15)` | `#fcd34d` | Gold | All-rounder |
| `.badge-keeper` | `rgba(59,130,246,0.15)` | `#93c5fd` | Blue | Wicket-keeper |
| `.badge-t20` | `rgba(139,92,246,0.15)` | `#c4b5fd` | Purple | T20 format |
| `.badge-odi` | `rgba(22,163,74,0.15)` | `#4ade80` | Green | ODI format |
| `.badge-test` | `rgba(251,191,36,0.15)` | `#fcd34d` | Gold | TEST format |
| `.badge-t10` | `rgba(220,38,38,0.15)` | `#f87171` | Red | T10 format |
| `.badge-won` | `rgba(22,163,74,0.2)` | `#4ade80` | — | Won result |
| `.badge-loss` | `rgba(220,38,38,0.15)` | `#f87171` | — | Lost result |

## 10. Modals

### Overlay
- Fixed fullscreen, `background: rgba(3,10,3,0.85)`, `backdrop-filter: blur(8px)`
- Centered flex, padding `1rem`

### Modal Card
- `max-width: 480px` (default), `max-height: 90vh`, overflow-y scroll
- Animation: `scaleIn 0.3s cubic-bezier(0.34,1.56,0.64,1)`
- Custom thin scrollbar: green thumb

### Close Button (`.modal-close-x`)
- `34×34px`, red-tinted glass, red hover glow

---

## 11. Page-by-Page Design (Deep Specification)

The following section outlines the exhaustive, micro-level design specifications for every single page in the CricketStats Pro application. Every layout, interaction, state, and visual attribute is detailed to ensure pixel-perfect and functionally complete implementation.

### 11.1 Login Page (`login.html`)

**Architectural Layout & Grid**:
- **Wrapper**: A full viewport flexbox container (`min-height: 100vh`, `display: flex`, `align-items: center`, `justify-content: center`).
- **Background Layering**: Fixed `.stadium-bg-overlay` underneath, with a `rgba(2, 8, 2, 0.85)` radial gradient mask to ensure the form remains the focal point while retaining the sports aesthetic.
- **Card Constraints**: The central `.auth-card` uses `width: 100%`, `max-width: 440px`, and responsive padding (`3rem 2.5rem` on desktop, `2rem 1.5rem` on mobile).

**Visual Hierarchy & Typography**:
- **Logo Block**: Centered at the top. The cricket emoji (🏏) has `font-size: 3.5rem` with a subtle `text-shadow: 0 0 20px rgba(14, 165, 233, 0.4)`. The "CRICKETSTATS" text is `Orbitron`, `font-weight: 800`, `2.2rem`, colored with `var(--gradient-main)` using `background-clip: text`. The subtitle "ANALYTICS PLATFORM" is `Poppins`, `0.75rem`, `letter-spacing: 3px`, and colored `var(--text-muted)`.
- **Spacing**: A strict `1.5rem` vertical rhythm (`gap: 1.5rem` or `margin-bottom: 1.5rem`) separates the logo block, flash messages, form inputs, and the submit button.

**Component Specifics & Interactions**:
- **Input Fields (`.form-control`)**: 
  - *Base State*: Height of `48px`, `border-radius: var(--radius-input)`, background `rgba(22, 163, 74, 0.06)`, border `1px solid rgba(34, 197, 94, 0.2)`. Text color is `var(--text)`, placeholder color is `rgba(148, 163, 184, 0.5)`.
  - *Focus State*: Border transitions to `rgba(34, 197, 94, 0.8)`, and a glowing `box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.15)` appears. Transition duration is `250ms ease`.
  - *Autofill State*: Overrides browser default autofill with a dark green inset shadow (`box-shadow: inset 0 0 0 50px #0a150a`).
- **Login Button (`.btn-primary`)**:
  - *Base State*: Height `50px`, width `100%`, `border-radius: var(--radius-input)`. Background is `var(--gradient-main)`. Font is `Poppins`, `weight: 600`, `font-size: 1.05rem`, `letter-spacing: 0.5px`. Text color is pure white `#ffffff`.
  - *Hover State*: Translates up by `-2px`. Box-shadow expands from `0 4px 15px rgba...` to `0 8px 25px rgba(14, 165, 233, 0.5)`.
  - *Active State*: Translates down by `1px` relative to base, shadow reduces to inner glow.
  - *Disabled/Loading State*: Opacity drops to `0.6`, cursor changes to `not-allowed`, and a CSS spinner replaces the text.

**Animations & Edge Cases**:
- **Entrance Animation**: The card enters via `.scaleIn` (`0.4s cubic-bezier(0.34, 1.56, 0.64, 1)`).
- **Error States**: If login fails, inputs receive a `.has-error` class changing borders to `var(--danger)` (`#ef4444`) and triggering a `shake 0.4s` horizontal keyframe animation. A flash message (`.flash-error`) slides down from the top edge.

---

### 11.2 Signup Page (`signup.html`)

**Architectural Layout & Grid**:
- Mirrors the Login Page layout strictly to prevent UI jumping when toggling between the two auth states.

**Role Selection & Dynamic UI**:
- **Select Dropdown (`#role-select`)**: Matches `.form-control` styling but includes a custom SVG chevron down icon on the right (via `background-image`). 
- **Dynamic Admin Key Input**: Wrapped in a `.collapse-container`. When "Administrator" is selected, the container expands using max-height animation (`max-height: 0` to `max-height: 100px` over `0.3s ease-out`). It reveals an `input[type="password"]` with an orange/gold warning border (`1px solid var(--gold-dark)`) to indicate elevated privileges.

**Password Strength Indicator (Minor Detail)**:
- A subtle `.strength-meter` below the password field: 4 segment bars. They light up red, yellow, blue, green dynamically based on character count, casing, numbers, and symbols.
- Text helper: "Minimum 8 characters, 1 number." appears in `0.7rem` `var(--text-muted)`.

---

### 11.3 Dashboard (`index.html`)

**Architectural Layout & Grid**:
- **Navigation (Global)**: Two-tiered sticky header. `nav-top` height `70px`, `nav-bottom` height `50px`. Backdrop blur `12px` and background `rgba(2, 8, 2, 0.9)`. Border bottom `1px solid rgba(255, 255, 255, 0.05)`.
- **Page Hero**: Flexbox `row`, `align-items: center`, `justify-content: space-between`. Padding `2rem 0`.
- **Main Grid**: The `.stats-grid` is a CSS Grid (`grid-template-columns: repeat(auto-fit, minmax(200px, 1fr))`, `gap: 1.5rem`).
- **Content Split**: Below stats, a `grid-template-columns: 2fr 1fr` layout for "Recent Match Activity" (left) and "Quick Actions / Live" (right). Collapses to `1fr` below `1100px`.

**Visual Hierarchy & Typography**:
- **Stat Boxes (`.stat-box`)**: 
  - *Background*: `rgba(15, 23, 42, 0.4)`. 
  - *Border*: `1px solid rgba(56, 189, 248, 0.1)`. 
  - *Value*: `Orbitron`, `2.4rem`, `font-weight: 700`, color `var(--text)`.
  - *Label*: `Poppins`, `0.85rem`, uppercase, `var(--text-muted)`.
  - *Hover*: Border color transitions to `var(--primary)`, a subtle background gradient `radial-gradient(circle at top right, rgba(14,165,233,0.1), transparent)` fades in.

**Component Specifics & Interactions**:
- **Tour Mini Cards (`.tour-mini-card`)**: 
  - Used in dashboard for quick tournament status. Height `auto`, padding `1.2rem`.
  - Contains a `progress` element (`height: 6px`, `border-radius: 3px`). The `::-webkit-progress-value` uses `var(--gradient-main)`.
  - The header of the card includes a pulsing live dot (`.live-indicator`) if the tournament is active (uses `@keyframes pulse-green`).
- **Recent Matches Table**: 
  - Rows (`tr`) have a `transition: background 0.2s`. Hover changes background to `rgba(255, 255, 255, 0.03)`.
  - Winner text is bolded and colored `var(--success)`. Loser is slightly muted `opacity: 0.8`.
  - Action buttons (`.btn-sm`) within the table appear fully opaque on row hover, otherwise `opacity: 0.6`.

---

### 11.4 Tournaments Page (`tournaments.html`)

**Architectural Layout & Grid**:
- **Schedule vs Bracket Toggle**: Handled via `.filter-btn-group` in the section head. `display: flex`, `background: rgba(0,0,0,0.3)`, `border-radius: 12px`, `padding: 4px`. 
- **Active Filter Button**: Receives `background: var(--card-bg)`, `box-shadow: 0 2px 8px rgba(0,0,0,0.2)`.

**Component Specifics & Interactions**:
- **Tournament Wizard Modal**: 
  - *Overlay*: `backdrop-filter: blur(10px)`.
  - *Stepper*: 4 steps. `.step-circle` is `32x32px`, `border-radius: 50%`. Inactive is gray, Active is `var(--primary)`, Completed gets a checkmark icon. An SVG line connects them, filled dynamically with a green stroke path via CSS transition.
  - *Team Selection Grid*: `repeat(auto-fill, minmax(140px, 1fr))`. `.team-select-card` has a checkbox hidden by `appearance: none`. Selecting it toggles a massive visual change: background shifts to `rgba(34, 197, 94, 0.15)`, border becomes `2px solid var(--success)`, and a custom checkmark SVG scales in at the top right.
  
**Data Tables**:
- "Running Tournaments" table includes a circular progress SVG for completion percentage. The stroke color shifts from red (0-33%) to gold (34-66%) to green (67-100%).

---

### 11.5 Matches Page (`matches.html`)

**Architectural Layout & Grid**:
- **Dual State Architecture**: The page seamlessly swaps between List View and Scorecard View without page reload. Container transitions via opacity crossfade (`0.3s ease`).
- **Format Filters**: `.filter-nav` spans horizontally. Sticky on mobile. Buttons have `white-space: nowrap`, hiding horizontal scrollbar but allowing touch scrolling.

**Deep Dive: Scorecard Detail View**:
- **Header**: High-contrast, monumental typography. Teams are separated by a neon 'VS'. Score (e.g., `184/4`) is in `Orbitron 3rem`, text-shadow `0 0 15px rgba(251, 191, 36, 0.4)`. 
- **Innings Tabs**: `.innings-tab-group` uses `display: inline-flex`, `border-bottom: 2px solid rgba(255,255,255,0.1)`. The `.active` tab has a pseudo-element `::after` acting as a bottom border indicator (`height: 2px`, `background: var(--gradient-main)`) that animates position.
- **Batting Table (`.sc-table`)**:
  - Extremely dense data layout. `font-size: 0.9rem`.
  - Dismissal text (e.g., `c Kohli b Bumrah`) is strictly `0.8rem` `var(--text-muted)` `font-style: italic`.
  - Strike Rate (SR) column is conditionally colored: < 100 is gray, > 150 is gold, > 200 is neon green.
  - Hovering a row highlights it, but hovering the 'Dismissal' text triggers a small tooltip detailing the exact over and ball number.

**Deep Dive: Ball Entry Layout (Admin Live Scoring)**:
- **Left Column (Context)**: 
  - `.be-over-dot` indicators: `width: 24px`, `height: 24px`. Dot for 'W' (Wicket) pulses red. Dot for '6' has a gold radial gradient.
- **Right Column (Numpad)**: 
  - Grid: `grid-template-columns: repeat(3, 1fr)`. Buttons are massive touch targets (`min-height: 64px`, `font-size: 1.5rem` Orbitron).
  - Press interactions must be instantaneous. `:active` state scales down `.95` and changes background to solid color (e.g., Run '4' changes to solid gold, text changes to black).
  
---

### 11.6 Players Page (`players.html`)

**Architectural Layout & Grid**:
- **Grid Layout**: `#players-grid` uses `grid-template-columns: repeat(auto-fill, minmax(280px, 1fr))`. `gap: 2rem` to allow breathing room for the visually heavy player cards.

**Deep Dive: Player Card (`.player-card`) & Access Control**:
- **Dimensions**: `height: 380px`, `border-radius: 20px`. 
- **Background**: Deep obsidian `#0a0a0c`.
- **Hero Image / Pic (`.pc-hero`)**: Essential to the design. Takes top `240px`. The player's image is strictly enforced. `mix-blend-mode: luminosity` on hover to reveal full color from a desaturated base state. 
- **Role Accent Stripe**: A `4px` absolute positioned bar on the left edge. Green for Batsman, Red for Bowler, Gold for All-rounder.
- **Card Body**: The player's last name and first name are aggressively styled. The primary display for fans is strictly **Name, Pic, and Role**. 
- **Role-Based Access Control (RBAC)**:
  - **Fans/Users**: Can only view the core details: Name, Pic, and Role.
  - **Admins**: Granted edit buttons over the card. Can update the Pic, Name, and basic biographical Data.
  - **Managers**: Granted unrestricted edit controls. Can update *everything*, including detailed stats, career data, and micro-stats (Matches, Runs/Wickets, Avg).

**Deep Dive: Profile Detail View**:
- **Hero Section (`.profile-hero`)**: Flexbox layout. Image is `240x240px`. The name has a massive `Orbitron 3.5rem` sizing.
- **Career Pills (`.profile-career-pills`)**: 
  - Display flex. Each pill has a frosted glass look.
  - Hovering a pill (e.g., "Centuries: 14") rotates it slightly (`transform: perspective(400px) rotateX(10deg)`).
- **Charts**: The Chart.js canvas uses a custom tooltip with `backdrop-filter: blur(5px)`, matching the theme's glassmorphism.

---

### 11.7 Teams Page (`teams.html`)

**Architectural Layout & Grid**:
- **ICC Rankings View**: The table is heavily customized. The Rank column (`td:first-child`) uses `Orbitron`, and ranks 1, 2, and 3 have specific gradient backgrounds masking the text (Gold, Silver, Bronze respectively).
- **Team Roster Grid**: `grid-template-columns: 300px 1fr`. Left side is the team logo/featured player graphic. Right side is the comprehensive **Roster List** (grid of `.roster-player-chip`).

**Component Specifics & Interactions**:
- **Add Team Form (`.glass-card.add-team`)**: 
  - Uses CSS Grid for inputs: `grid-template-columns: 1fr 1fr`. 
  - **Manager Name**: Must be included as a primary field. Coach, Manager Name, and Captain inputs sit in the grid.
  - Country input includes an auto-complete datalist styled with a custom dropdown UI overlay.
- **Roster List / Roster Chips (`.roster-player-chip`)**:
  - The team view must display the full roster list explicitly.
  - `height: 48px`, `border-radius: 24px`, `background: rgba(255,255,255,0.03)`.
  - Left side contains a 32x32 player avatar.
  - Right side has the role icon (🏏, 🎯).
  - Hovering scales the chip by `1.03` and applies a `box-shadow: 0 4px 12px rgba(0,0,0,0.3)`.

---

### 11.8 Rankings Page (`rankings.html`)

**Architectural Layout & Grid**:
- **Dual Column Design**: `grid-template-columns: 1fr 1fr` directly pitting Teams against Players. Gap `2rem`.
- **Responsive**: Below `1024px`, stacks vertically. 

**Visual Hierarchy & Typography**:
- **Format Tabs (T10, T20, ODI, TEST)**: 
  - Underline animation. An absolute positioned `div` acts as an underline, translating X position and width based on the active tab using JS `getBoundingClientRect()`.
- **Form Chips (`.form-chips`)**: 
  - `display: flex`, `gap: 4px`. 
  - `width: 18px`, `height: 18px`, `border-radius: 50%`, `font-size: 0.6rem`, `display: flex`, `align-items: center`, `justify-content: center`.
  - W (Win) = Background `var(--success)`. L (Loss) = Background `var(--danger)`. T (Tie) = Background `var(--gold-dark)`.
- **Rating Column**: The ICC Rating number is bold, Orbitron, and right-aligned. The progress bar underneath the rating scales dynamically relative to the #1 rank's rating.

---

### 11.9 Records Page (`records.html`)

**Architectural Layout & Grid**:
- **Masonry/Grid**: `.records-grid` uses `grid-template-columns: repeat(auto-fit, minmax(320px, 1fr))`. 

**Component Specifics & Interactions**:
- **Record Card (`.record-card`)**: 
  - Contains a top 5 list. 
  - **#1 Entry**: The first item is significantly larger. `font-size: 1.2rem`. Contains a larger player avatar (`48x48px`). The stat value is colored `var(--gold-bright)`.
  - **#2-5 Entries**: Standard list items. `border-bottom: 1px dashed rgba(255,255,255,0.1)`. Avatar is `32x32px`. Stat value is `var(--text)`.
  - **Hover Effects**: Hovering any list item reveals a "View Player" chevron (`>`) that slides in from the right (`transform: translateX(0)` from `10px`, `opacity: 1` from `0`).

---

### 11.10 AI Stats Page (`stats.html`)

**Architectural Layout & Grid**:
- **Header**: Massive, immersive typography. "AI Stats Explorer" uses a cyber-gradient (`--gradient-cyber`). A subtle SVG neural network animation plays in the background of the header area.
- **Query Builder (`.ai-query-card`)**: 
  - A sticky container at the top of the page. `z-index: 100`.
  - Uses CSS Grid to align inputs perfectly. Transition between modes (e.g., H2H vs PvP) causes input fields to slide in/out using `.slideFadeIn` and `.slideFadeOut` animations.

**Deep Dive: Results Panels**:
- **Loading State (`.ai-loading`)**: 
  - Crucial for UX. A multi-step loading message. "Connecting to DB..." -> "Crunching numbers..." -> "Rendering visualization...". 
  - Spinner is a custom SVG ring rotating with a glowing cyan shadow.
- **KPI Grid (`.ai-kpi-grid`)**: 
  - Top of every result. 4 massive numbers. `border-left: 3px solid var(--neon-blue)`. 
  - The numbers count up from 0 to their final value using a JS `requestAnimationFrame` counter.
- **Radar Charts (Player vs Player)**: 
  - Uses Chart.js Radar type. Background is `rgba(56,189,248, 0.1)`. Polygon borders are neon blue and neon pink to distinctly contrast the two players. Grid lines are `rgba(255,255,255,0.05)`.
- **Match Log Table**: 
  - Zebra striping is disabled in favor of hover-only highlighting to keep the data incredibly clean.
  - "Highlight" rows: Matches where a player scored > 50 or took > 3 wickets have a subtle gold left border.

---
## 12. Scorecard System

### Scorecard Header
- `.scorecard-header`: flex row with Team 1 | VS | Team 2
- Runs in Orbitron bold `2.4rem`, gradient text

### Scorecard Tabs (`.sc-mode-tabs`)
- Two-column segmented control: Overview | Scorecard & Details
- Active: gradient background (green → gold), dark text
- Container: max-width 640px, centered

### Broadcast Batting Table (`.sc-*` classes)
- 7 columns: Batsman | Dismissal | Runs | Balls | 4s | 6s | SR
- **Out rows** (`.sc-out`): gold name, pink strikethrough, white runs
- **Not out rows** (`.sc-notout`): full mint-green bar, dark text
- **Yet to bat** (`.sc-dnb`): dimmed (0.6 opacity), dash stats

### Bowling Table
- Columns: Name | O | M | R | W | Econ | Dots | 4s | 6s

### Match Overview (`.mo-*` components)
- Status pills, winner card, team split cards, compare cards
- Win probability bar with progress fill

---

## 13. Ball Entry Layout

### Two-Column Grid (`.be-grid`)
```css
grid-template-columns: 1fr 1fr;
gap: 1.5rem;
/* Collapses to 1fr at ≤900px */
```

### Left Column
| Component | Class | Content |
|-----------|-------|---------|
| Score Head | `.be-score-head` | Team badges (batting/bowling), main score (Orbitron `3.2rem`), CRR |
| Over Timeline | `.be-over` | 6 circular dots (`.be-over-dot`), color-coded by ball type |
| Batters | `.be-batters` | Striker + non-striker with runs/balls |
| Bowler | `.be-bowler` | Name, OV/M/R/W stats |

### Right Column: Numpad
| Group | Buttons |
|-------|---------|
| Runs | 0, 1, 2, 3, 4 (gold), 6 (gold) |
| Extras | WD, NB, BYE, LB, 5 PEN, Retire |
| Actions | OUT (red gradient), UNDO (muted) |

### Over Timeline Dots
- 6 fixed circular indicators per over
- Filled sequentially as balls are bowled
- Previous over dots shown faded
- Color coding: runs (blue), 4 (gold), 6 (gold bright), wicket (red), wide (blue), noball (purple), extra (muted)

---

## 14. Match Box (Schedule View)

```css
.match-box {
    border-radius: 14px;
    border: 1px solid rgba(148,163,184,0.16);
    background: linear-gradient(180deg, rgba(15,23,42,0.82), rgba(8,12,20,0.88));
    padding: 0.8rem 0.85rem;
}
```
- Hover: translateY(-2px), blue border glow
- `.is-done`: green border
- `.is-live`: gold border

---

## 15. Bracket System

### Modal Bracket (`.bracket-container`)
- Horizontal flex layout with rounds
- Each round: vertical stack of match cards
- Connectors between rounds (vertical lines)
- Match cards: team names, scores, winner tick

### Schedule Bracket (`.bracket-board`)
- Column-based layout (`.bracket-columns`)
- Each column: title + match cards + connector lines

---

## 16. Tournament Wizard

### Format Cards (`.fmt-grid`)
- CSS Grid: `repeat(auto-fill, minmax(220px, 1fr))`
- Each card: title + description, selectable with blue border glow

### Intensity Cards (`.intensity-options`)
- Vertical stack, radio-style selection
- Selected: blue border + blue background tint

### Team Checkbox Grid (`.teams-checkbox-grid`)
- CSS Grid: `repeat(auto-fill, minmax(200px, 1fr))`
- Each card: checkbox + flag + team name
- Selected: green border + green background tint

---

## 17. Charts

- Chart.js library for bar/line/doughnut charts
- Used in: Player profile batting/bowling panels, AI Stats year-by-year, Match overview win probability
- Dark theme styling: transparent backgrounds, light text, colored datasets

## 18. Animations

### View Transitions
- All pages: `<meta name="view-transition" content="same-origin">`
- Navigation wrapped in `document.startViewTransition()`

### Flash Messages
- Toast notifications (`.flash`): success (green) or error (red)
- Auto-remove after 3.5s
- `toastIn` animation: slide from right

### Entrance Animations
- `.fadeInUp`: 0.6–0.8s ease-out with delays
- `.scaleIn`: modal card entrance

## 19. Responsive Breakpoints

| Breakpoint | Behavior |
|-----------|----------|
| ≤ 1100px | Dashboard grid collapses to single column |
| ≤ 980px | Rankings/tournament grids collapse to single column |
| ≤ 900px | Ball entry grid collapses to single column |
| ≤ 700px | Profile hero stacks vertically (180×180px image), team roster collapses, nav adjusts, bracket stacks |

## 20. Player Image System

| Path | Purpose |
|------|---------|
| `Players Pics/{Name}.png` | Primary image |
| `Players Pics/{Name} crop.png` | Cropped variant (fallback) |
| `dummy.png` | Root fallback |

### Player Card Hero (`.pc-hero`)
- Height: 220px, `object-fit: contain`, `object-position: center top`
- Background: `#060505`
- Gradient mask at bottom fading into card body
- Hover: scale 1.06x

### Player Profile Image (`.profile-hero-img`)
- 220×220px container, `border-radius: 16px`, `overflow: hidden`
- Image: `object-fit: contain`, `object-position: center top`
- Mobile: 180×180px
- Border: `1px solid rgba(56,189,248,0.25)`
- Box-shadow: `0 0 28px rgba(56,189,248,0.15)`

### Team Roster Featured Image
- Height: 280px, `object-fit: contain`

## 21. Auth Pages

### Auth Card
- `max-width: 440px`, centered vertically
- `backdrop-filter: blur(24px)`
- `::before` top accent bar (gradient-main, 3px)
- Logo: 3.5rem cricket emoji + Orbitron "CRICKETSTATS" title + "ANALYTICS PLATFORM" subtitle
- Form labels with emoji icons
- Submit button: full-width `.btn.btn-primary`
- Footer link to alternate auth page

## 22. Flash Toast System

```css
.flash {
    padding: 0.9rem 1.5rem;
    border-radius: 12px;
    font-size: 0.88rem;
    font-weight: 600;
    min-width: 260px;
    max-width: 360px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.4);
}
.flash-success { background: rgba(22,163,74,0.2); border: 1px solid rgba(34,197,94,0.4); color: #4ade80; }
.flash-error   { background: rgba(220,38,38,0.2); border: 1px solid rgba(220,38,38,0.4); color: #f87171; }
```
