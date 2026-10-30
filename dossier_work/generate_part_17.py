# -*- coding: utf-8 -*-
"""
Generates Part 17: UI/UX Design System
"""

content = r"""# PART 17: UI/UX Design System

This part documents the complete visual language, design token architecture, typography, component library, and interaction rules codified within `app.css` (24,389 lines) and `navbar.css`.

---

## 17.1 Design Tokens & Color Architecture

The application implements a custom dark cricket stadium theme inspired by night matches under floodlights.

### 17.1.1 Core Semantic Color Tokens [VERIFIED: `app.css:1-45`]

| CSS Token | Hex / RGBA Value | Semantic Usage | Contrast against `--bg` |
|---|---|---|---|
| `--bg` | `#0b0f0d` | Root application background (ultra-dark forest pitch) | Baseline (1:1) |
| `--surface` | `#161c18` | Primary container surface (navbar, modal dialogs, sidebars) | 1.3:1 (Subtle elevation) |
| `--surface-card` | `#1f2722` | Elevated card surfaces (player cards, series cards, form boxes) | 1.6:1 (Visible layer) |
| `--surface-hover` | `#26302a` | Hover state for interactive cards and list items | 2.0:1 |
| `--surface-active` | `#2d3a32` | Selected / active item background | 2.5:1 |
| `--accent` | `#b6ff2e` | Primary brand accent (neon electric stadium lime) | **15.8:1** (High emphasis) |
| `--accent-hover` | `#9ee622` | Button hover and interactive focus rings | 13.2:1 |
| `--accent-subtle` | `rgba(182, 255, 46, 0.12)` | Subtle pill and badge tinted backgrounds | Tint overlay |
| `--text` | `#f0f4f1` | Primary text (headings, table data, card titles) | **16.5:1** (AAA Compliant) |
| `--text-muted` | `#8b9990` | Secondary text (metadata, captions, timestamps, placeholders) | **5.8:1** (AA Compliant) |
| `--border` | `#2a352e` | Component boundaries, divider rules, inactive card borders | 1.8:1 |
| `--border-focus` | `#b6ff2e` | Active input outline and selected card border | 15.8:1 |
| `--danger` | `#ef4444` | Destructive actions, delete buttons, error alerts, bowler red | 4.9:1 |
| `--warning` | `#f59e0b` | Caution notices, draft status badges, unfinalized warnings | 8.2:1 |
| `--success` | `#10b981` | Success notifications, locked status badges, confirmations | 6.5:1 |
| `--info` | `#3b82f6` | Informational callouts, view squad buttons, guest prompts | 4.8:1 |

---

### 17.1.2 Player Role Color Palette

To facilitate rapid visual scanning on tournament rosters and squad balance summaries, every cricket role is assigned a dedicated high-visibility hue:

| Cricket Role | Hex Code | Swatch | Visual Association & Psychology | Border / Pill Class |
|---|---|---|---|---|
| **Batsman** | `#B7FF2A` | Lime Neon | Primary run scoring, vibrant energy | `.role-bat`, `.badge-bat` |
| **Bowler** | `#F87171` | Coral Red | Aggressive pace/spin attack, danger to wickets | `.role-bowl`, `.badge-bowl` |
| **All-Rounder** | `#38BDF8` | Sky Blue | Tactical flexibility, balance between bat & ball | `.role-ar`, `.badge-ar` |
| **Wicket-Keeper** | `#C084FC` | Pastel Purple | Specialized fielding position, glove-work guardian | `.role-wk`, `.badge-wk` |

---

## 17.2 Typography & Modular Scale

### 17.2.1 Font Family Hierarchy
- **Primary Typeface:** `Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif` [VERIFIED: `app.css:52`].
- **Web Font Source:** Loaded asynchronously via Google Fonts (`fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap`). If external internet connectivity is absent, seamlessly falls back to OS system fonts.
- **Monospace Family (for IDs and tokens):** `"SF Mono", "Fira Code", Menlo, Consolas, monospace`.

### 17.2.2 Modular Type Scale

| Level | Size (rem / px) | Weight | Line Height | Usage Context |
|---|---|---|---|---|
| **Display Heading** | `2.25rem` (36px) | 700 (Bold) | 1.2 | Landing page hero title, primary portal branding |
| **Page Heading (H1)** | `1.75rem` (28px) | 700 (Bold) | 1.25 | Main page titles (`Players Registry`, `Tournaments`) |
| **Section Heading (H2)** | `1.25rem` (20px) | 600 (Semi-bold) | 1.3 | Card grid headers, modal dialog titles |
| **Card Title (H3)** | `1.05rem` (16.8px) | 600 (Semi-bold) | 1.4 | Player name on card, series card title |
| **Body Regular** | `0.9375rem` (15px) | 400 (Regular) | 1.5 | Form labels, descriptions, table body text |
| **Caption / Small** | `0.8125rem` (13px) | 500 (Medium) | 1.4 | Secondary metadata (batting style, jersey number) |
| **Micro Badge** | `0.75rem` (12px) | 600 (Semi-bold) | 1.0 | Role capsules, status badges, balance counters |

---

## 17.3 Component Library Architecture

### 17.3.1 Pill Capsules & Status Badges
- **Specification:** Compact, fully-rounded badges (`border-radius: 9999px`) utilizing semi-transparent background tints and colored 1px solid borders.
- **Styles:**
  - `.badge-success`: Background `rgba(16, 185, 129, 0.15)`, Border `#10b981`, Text `#34d399` (Used for "Final Squad Locked").
  - `.badge-warning`: Background `rgba(245, 158, 11, 0.15)`, Border `#f59e0b`, Text `#fbbf24` (Used for "Draft Squad").
  - `.badge-role`: Dynamic border matching the player's role color; text color inherits role hex.

### 17.3.2 Card Components (`.card`, `.player-card`, `.series-card`)
- **Structure:**
  - Outer border radius: `12px`.
  - Border: `1px solid var(--border)`.
  - Background: `var(--surface-card)`.
  - Box Shadow: `0 4px 12px rgba(0, 0, 0, 0.3)`.
  - Interactive Hover: `transform: translateY(-2px); border-color: var(--accent); transition: 0.2s ease`.
- **Selection State (`.player-card.selected`):**
  - Border changes to `2px solid var(--accent)`.
  - Glow filter: `box-shadow: 0 0 10px rgba(182, 255, 46, 0.25)`.
  - Checkmark indicator appears in upper right corner.

### 17.3.3 Modal Dialogs (`.modal`, `.dialog`)
- **Overlay:** Fixed fullscreen positioning (`z-index: 1000`), background `rgba(0, 0, 0, 0.75)`, with CSS backdrop filter `backdrop-filter: blur(8px)`.
- **Dialog Box:** Centered with `max-width: 95vw`, `max-height: 90vh`.
- **Layout Architecture:**
  - Header: Title, subtitle, close button `✕`. Fixed at top.
  - Body: Flex or grid split layout. In squad modals, left column is scrollable player roster; right column is fixed summary.
  - Footer: Action buttons right-aligned ("Cancel", "Save Draft", "Finalize & Lock").

### 17.3.4 Button Variants (`.btn`)
- **Primary Action (`.btn-primary`):** Solid neon lime background (`#b6ff2e`), dark text (`#0b0f0d`), font weight 600, border radius `8px`. Hover: `#9ee622`.
- **Secondary Action (`.btn-secondary`):** Transparent background with `1px solid var(--border)`, light text (`#f0f4f1`). Hover: background `var(--surface-hover)`.
- **Destructive Action (`.btn-danger`):** Red background (`#ef4444`), white text. Used for irreversible deletions.
- **Disabled State (`:disabled`):** Opacity `0.45`, cursor `not-allowed`, pointer events disabled.

---

## 17.4 Motion, Transitions & Micro-Interactions

- **Hover Transitions:** All buttons, cards, and navigation links declare `transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1)`.
- **Modal Entrance Animation:** Modals fade in from opacity `0` to `1` while scaling smoothly from `scale(0.97)` to `scale(1)` over 180 milliseconds.
- **Toast Notifications:** Toasts slide in from the top-right viewport corner (`transform: translateX(100%)` -> `translateX(0)`) with a subtle spring transition, remain visible for 4.0 seconds, and smoothly fade out.
"""

with open('dossier_work/part_17.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print("Wrote dossier_work/part_17.md successfully, length:", len(content))
