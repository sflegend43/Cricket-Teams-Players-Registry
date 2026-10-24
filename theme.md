# Cricket Registry Design System & Theme Specification

This document defines the complete visual design system and theme extracted from the new Cricket Registry landing page (`landing.html`). Use these tokens, variables, component styles, and guidelines to apply this cohesive theme across all pages in the registry.

---

## 1. Design Overview

* **Theme Concept:** Modern dark sports registry with high-contrast electric lime accents.
* **Mood:** Sleek, high-performance, focused, and professional.
* **Canvas Colors:** Deep carbon black (`#0b0f0d`) and deep alternate (`#121614`).
* **Accent Color:** Electric Lime (`#b6ff2e`), paired with soft lime tints (`rgba(182, 255, 46, 0.14)`) and glowing focus states.
* **Text Contrast:** Crisp off-white (`#f4f5f2`) for headings and cool grey (`#a1a1a8`) for secondary content.

---

## 2. Color Palette & Token Reference

| Token Name | Hex / RGBA Value | Usage |
| :--- | :--- | :--- |
| **Canvas Background** | `#0b0f0d` | Main page background across all registry pages |
| **Section Alternate** | `#121614` | Alternate sections (About, How It Works, Footer) |
| **Card / Surface** | `#161c18` | Elevated cards, modal dialogs, and menu panels |
| **Sub-Surface / Row** | `#141a17` | Nested item rows, input fields, inner containers |
| **Primary Accent** | `#b6ff2e` | Primary CTAs, active pills, logo accent, key highlights |
| **Accent Hover** | `#cbff5c` | Hover state for buttons and links |
| **Accent Tint (Soft)** | `rgba(182, 255, 46, 0.14)` | Eyebrow pills, icon badges, secondary chip fills |
| **Accent Border** | `rgba(182, 255, 46, 0.25)` | Header bottom border, focused inputs, card hover borders |
| **Accent Glow** | `0 0 24px rgba(182, 255, 46, 0.35)` | Glowing shadow for primary CTAs |
| **Border Default** | `#232b26` | Standard card, container, and divider borders |
| **Border Subtle** | `#36423b` | Pill borders, active outlines, strong lines |
| **Text Primary** | `#f4f5f2` | Headings, active labels, primary button text (on dark) |
| **Text Muted** | `#a1a1a8` | Paragraphs, descriptions, inactive nav links, timestamps |
| **Text On Accent** | `#0b0f0d` | Text inside `#b6ff2e` buttons and highlighted chips |
| **Text On Accent Dark**| `#2c3a0a` | Subtitle text on the full lime CTA card |

---

## 3. Typography System

* **Font Family:** `'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`
* **Google Fonts Import:**
  ```html
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  ```

### Hierarchy & Scale

* **Hero H1:** `56px` | Weight: `800` | Line Height: `1.1` | Letter Spacing: `-1.1px` | Color: `#f4f5f2`
* **Section H2:** `40px` | Weight: `700` | Line Height: `1.2` | Letter Spacing: `-0.4px` | Color: `#f4f5f2`
* **Card H3:** `20px` | Weight: `600` | Line Height: `1.3` | Color: `#f4f5f2`
* **Eyebrow Label:** `12px` | Weight: `700` | Letter Spacing: `1.2px` | Uppercase | Color: `#b6ff2e`
* **Body Large (Intro):** `18px - 19px` | Weight: `400` | Line Height: `1.6` | Color: `#a1a1a8`
* **Body Regular:** `15px - 16px` | Weight: `400` | Line Height: `1.6` | Color: `#a1a1a8`
* **Small / Badges:** `13px - 14px` | Weight: `500 - 600` | Color: `#a1a1a8` / `#b6ff2e`

---

## 4. Drop-in CSS Variables

Add this to `style.css` or the `:root` pseudo-class:

```css
:root {
    /* Colors */
    --cr-bg-canvas: #0b0f0d;
    --cr-bg-alt: #121614;
    --cr-bg-surface: #161c18;
    --cr-bg-row: #141a17;
    
    --cr-accent: #b6ff2e;
    --cr-accent-hover: #cbff5c;
    --cr-accent-tint: rgba(182, 255, 46, 0.14);
    --cr-accent-tint-strong: rgba(182, 255, 46, 0.25);
    --cr-accent-glow: 0 0 24px rgba(182, 255, 46, 0.35);
    
    --cr-border: #232b26;
    --cr-border-subtle: #36423b;
    --cr-border-highlight: rgba(182, 255, 46, 0.25);
    
    --cr-text-primary: #f4f5f2;
    --cr-text-muted: #a1a1a8;
    --cr-text-dark: #0b0f0d;
    
    /* Radii */
    --cr-radius-sm: 8px;
    --cr-radius-md: 12px;
    --cr-radius-lg: 20px;
    --cr-radius-full: 999px;
    
    /* Shadows */
    --cr-shadow-card: 0 4px 6px -1px rgba(0, 0, 0, 0.12);
    --cr-shadow-floating: 0 24px 60px rgba(0, 0, 0, 0.35);
}
```

---

## 5. Component Library & Class Definitions

### Buttons

```css
/* Base Button */
.btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 48px;
    padding: 14px 28px;
    border-radius: var(--cr-radius-sm);
    font-weight: 600;
    font-size: 16px;
    cursor: pointer;
    border: none;
    text-decoration: none;
    transition: all 0.2s ease;
    box-sizing: border-box;
}

/* Primary Button (Electric Lime) */
.btn-p {
    background: #b6ff2e;
    color: #0b0f0d;
}
.btn-p:hover {
    background: #cbff5c;
    color: #0b0f0d;
}

/* Outline Button */
.btn-o {
    background: transparent;
    color: #f4f5f2;
    border: 1px solid #36423b;
}
.btn-o:hover {
    border-color: #b6ff2e;
    color: #f4f5f2;
}
```

### Navigation Pills

```css
.nav-links {
    display: flex;
    gap: 4px;
    padding: 4px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid #232b26;
    font-size: 14px;
    font-weight: 600;
}

.nl {
    display: flex;
    align-items: center;
    min-height: 36px;
    padding: 4px 18px;
    border-radius: 999px;
    color: #a1a1a8;
    text-decoration: none;
    transition: color 0.25s ease, background 0.25s ease;
    cursor: pointer;
}
.nl:hover {
    color: #f4f5f2;
    background: rgba(255, 255, 255, 0.08);
}
.nl-on {
    background: rgba(182, 255, 46, 0.16) !important;
    color: #b6ff2e !important;
}
.nl-on:hover {
    background: rgba(182, 255, 46, 0.24) !important;
    color: #cbff5c !important;
}
```

#### ScrollSpy & Click State Logic

* Smooth scroll target alignment with sticky header: `html { scroll-behavior: smooth; scroll-padding-top: 84px; }`.
* When clicking any navigation link: `.nl-on` shifts immediately to the clicked link, mobile menu closes if open, and a short scroll lock prevents scrollspy jitter during animation.
* As the page is scrolled: active section is calculated via `getBoundingClientRect()` with an offset threshold (`180px`), dynamically moving `.nl-on` to the visible section (`Home`, `About`, `What's Inside`, `How It Works`). Bottom of page edge condition automatically highlights the final section.
```

### Cards & Surfaces

```css
.card {
    background: #161c18;
    border: 1px solid #232b26;
    border-radius: 20px;
    padding: 40px 32px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.12);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.card:hover {
    border-color: rgba(182, 255, 46, 0.35);
}
```

### Icon Badges & Number Steps

```css
/* Icon container */
.ico {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    background: rgba(182, 255, 46, 0.14);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 24px;
}
.ico svg {
    stroke: #b6ff2e;
}

/* Numbered Step Circle */
.num {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: #141a17;
    border: 2px solid #b6ff2e;
    color: #b6ff2e;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 24px;
}
```

### Filter Chips

```css
.chip {
    padding: 6px 14px;
    border-radius: 999px;
    border: 1px solid #36423b;
    color: #a1a1a8;
    font-size: 13px;
    font-weight: 600;
    background: transparent;
    cursor: pointer;
    transition: all 0.2s ease;
}
.chip:hover {
    border-color: #b6ff2e;
    color: #f4f5f2;
}
.chip-on {
    background: #b6ff2e;
    border-color: #b6ff2e;
    color: #0b0f0d;
}
.chip-on:hover {
    background: #cbff5c;
    border-color: #cbff5c;
    color: #0b0f0d;
}
```

### Data List Rows & Player Cards

```css
.row {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 14px 16px;
    border-radius: 12px;
    background: #141a17;
    border: 1px solid #232b26;
    transition: border-color 0.2s ease;
}
.row:hover {
    border-color: rgba(182, 255, 46, 0.35);
}

.player-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #232b26;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    color: #b6ff2e;
    font-size: 15px;
    border: 1px solid rgba(182, 255, 46, 0.2);
    flex-shrink: 0;
}

.player-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    background: rgba(182, 255, 46, 0.16);
    color: #b6ff2e;
    white-space: nowrap;
}
```

### Form Controls (Inputs, Selects, Modals)

```css
.form-control, .form-input {
    width: 100%;
    padding: 12px 16px;
    background: #141a17;
    border: 1px solid #232b26;
    border-radius: 8px;
    color: #f4f5f2;
    font-size: 14px;
    font-family: inherit;
    outline: none;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.form-control:focus, .form-input:focus {
    border-color: #b6ff2e;
    box-shadow: 0 0 0 2px rgba(182, 255, 46, 0.2);
}
```

### Hero Visual & Silhouette Blending

```css
/* Hero Section Background & Layout (52% / 48% Split) */
.hero-section {
    padding: 88px 24px 80px;
    background: 
        radial-gradient(ellipse 65% 55% at 76% 46%, #0d1210 0%, rgba(11, 15, 13, 0.88) 45%, transparent 75%),
        radial-gradient(ellipse at 85% 0%, rgba(182, 255, 46, 0.14), transparent 55%),
        #0b0f0d;
    overflow: hidden;
    position: relative;
}

.hero-grid {
    display: grid;
    grid-template-columns: 52% 48%;
    gap: 28px;
    align-items: center;
}

/* Hero Visual Showcase */
.hero-visual {
    position: relative;
    isolation: isolate;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    margin-top: -16px;
    min-height: 460px;
}

/* Ambient Lime Radial Glow (Centered behind batsman) */
.hero-glow {
    position: absolute;
    top: 18%;
    left: 28%;
    width: 44%;
    height: 48%;
    background: radial-gradient(
        ellipse at 50% 40%,
        rgba(182, 255, 46, 0.16) 0%,
        rgba(182, 255, 46, 0.05) 45%,
        transparent 72%
    );
    filter: blur(40px);
    z-index: 0;
    pointer-events: none;
    animation: heroGlowPulse 8s ease-in-out infinite alternate;
}

@keyframes heroGlowPulse {
    0% { opacity: 0.7; transform: scale(0.96); }
    100% { opacity: 1; transform: scale(1.04); }
}

/* Dedicated Image Wrapper with Radial Multi-Gradient Mask */
.hero-image-wrap {
    position: relative;
    z-index: 1;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    -webkit-mask-image: radial-gradient(
        ellipse 90% 82% at 50% 46%,
        black 46%,
        rgba(0, 0, 0, 0.88) 64%,
        rgba(0, 0, 0, 0.35) 82%,
        transparent 98%
    );
    mask-image: radial-gradient(
        ellipse 90% 82% at 50% 46%,
        black 46%,
        rgba(0, 0, 0, 0.88) 64%,
        rgba(0, 0, 0, 0.35) 82%,
        transparent 98%
    );
}

@supports (mask-composite: intersect) or (-webkit-mask-composite: source-in) {
    .hero-image-wrap {
        -webkit-mask-image: 
            radial-gradient(ellipse 92% 84% at 50% 46%, black 50%, rgba(0, 0, 0, 0.85) 68%, rgba(0, 0, 0, 0.3) 84%, transparent 98%),
            linear-gradient(to bottom, transparent 0%, black 10%, black 65%, rgba(0, 0, 0, 0.4) 84%, transparent 96%),
            linear-gradient(to right, transparent 0%, black 5%, black 95%, transparent 100%);
        mask-image: 
            radial-gradient(ellipse 92% 84% at 50% 46%, black 50%, rgba(0, 0, 0, 0.85) 68%, rgba(0, 0, 0, 0.3) 84%, transparent 98%),
            linear-gradient(to bottom, transparent 0%, black 10%, black 65%, rgba(0, 0, 0, 0.4) 84%, transparent 96%),
            linear-gradient(to right, transparent 0%, black 5%, black 95%, transparent 100%);
        -webkit-mask-composite: source-in;
        mask-composite: intersect;
    }
}

/* Scaled Hero Image (~90% visual column occupancy) */
.hero-image {
    width: 100%;
    height: auto;
    max-height: 580px;
    object-fit: contain;
    display: block;
    transform: scale(1.08);
    transform-origin: center center;
    animation: heroFadeInUp 0.85s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes heroFadeInUp {
    0% { opacity: 0; transform: translateY(20px) scale(1.08); }
    100% { opacity: 1; transform: translateY(0) scale(1.08); }
}

@media (prefers-reduced-motion: reduce) {
    .hero-glow { animation: none; }
    .hero-image { animation: none; opacity: 1; transform: scale(1.08); }
}
```

---

## 6. How to Migrate Existing Pages to this Theme

When updating `index.html`, `players.html`, `teams.html`, `login.html`, and `signup.html`:

1. **Replace Body Background & Text:**
   * Set `body { background: #0b0f0d; color: #f4f5f2; font-family: 'Inter', sans-serif; }`.
2. **Update the Navbar:**
   * Use a sticky capsule header with `backdrop-filter: blur(14px); background: rgba(14, 19, 16, 0.85); border: 1px solid rgba(182, 255, 46, 0.38);`.
   * Apply `.cr-links`, `.cr-link`, and `.cr-link-on` to the navigation bar.
3. **Update Cards & Tables:**
   * Replace white cards with `background: #161c18; border: 1px solid #232b26; border-radius: 20px;`.
   * Replace table rows with hover borders matching `rgba(182, 255, 46, 0.35)`.
4. **Update Buttons:**
   * Replace default blue or gradient buttons with `.btn-p` (lime fill with `#0b0f0d` dark text) or `.btn-o` (transparent with subtle border).
5. **Update Badges & Counters:**
   * Use `.eyebrow` pills or `.player-badge` with `rgba(182, 255, 46, 0.16)` background and `#b6ff2e` text.
6. **Dashboard Sports Analytics Interface (`index.html`):**
   * **Color Palette:** Background `#0B0F0D`, Cards/Panels `#141B17`, Elevated `#19221D`, Accent `#B7FF2A`, Border `#26332B`, Primary Text `#F4F7F2`, Secondary Text `#98A49C`.
   * **KPI Stats Grid (`.stats`):** 4 responsive KPI cards (**Total Players**, **Registered Teams**, **Active Squads**, **Series Tracked**) with lime tabular numbers, outline icons, and status badges.
   * **Signature Numbers Panel (`.numbers`):** Two-column card featuring abstract cricket pitch lines, speed streaks & cricket ball seam artwork on the left, paired with a dynamic SVG breakdown bar chart and tabular legend on the right.
   * **Interactive KPI Cards:** Cards feature hover elevation and direct navigation/modal actions (Total Players &rarr; `players.html`, Registered Teams &rarr; `teams.html`, Active Squads &rarr; `#squadsModal`, Series Tracked &rarr; `#seriesModal`).
   * **Clean Focused Layout:** Quick Access, Recently Added, and Activity sections omitted to keep the dashboard focused on primary KPIs and signature analytics without unnecessary noise.
