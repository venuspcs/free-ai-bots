# Work Order: Free AI Bots (News Aggregator & Savings Finder) Design Playbook Redesign

## 1. Objective & Scope
Redesign both desktop apps in `venuspcs/free-ai-bots` — **News Aggregator** (`news-aggregator/newsagg/{gui.py,page.py}`) and **Savings Finder** (`savings-finder/savfind/{gui.py,page.py}`) — to comply with the VeteranPrepper Design Playbook (Apple HIG, Material 3, Fluent 2, Carbon, Atlassian, Ant Design).
- **Leading system:** Fluent 2 (desktop spacing and ergonomics) with Material 3 responsive breakpoints.
- **Preserved functionality:** All existing features stay intact — About/Donate, News/Deals tabs, Topics/Picks, Sources, Schedule, Settings, tray integration, local AI summaries, and bookmarkable HTML pages.
- **Free app CTA:** Keep the prominent `"Help me keep this free - Sponsor Now"` CTA linking to `https://github.com/sponsors/venuspcs` in `README.md` and both About tabs.
- **Delivery:** Commit to branch `design-playbook-redesign` and open a Pull Request. Do not merge, tag, or publish.

## 2. Design System & Requirements
- **Light, Dark, and High-Contrast Themes (Playbook §7):**
  - Add a full Light Mode alongside refined Dark Mode and preserved High Contrast mode using semantic color tokens with >= 4.5:1 text contrast and >= 3:1 focus/border contrast.
- **Theme Toggle:**
  - Add a top header bar with a Theme Toggle button (`#themeToggle`) showing the mode the user switches TO (`"Dark Mode"` while in Light, `"Light Mode"` while in Dark/High Contrast), synced with Settings (`light`, `dark`, `high`), plus a matching `#theme-toggle` button on both generated HTML pages (`page.py`).
- **Accessibility, Responsive & Motion (Playbook §3–13):**
  - Remove the 20-second flashing red/gold border animation on both About Donate cards (Playbook §13).
  - Support 200% text scaling (`FREEBOTS_FONT_SCALE`), 320 px (400% zoom) through 1440 px window widths with zero outer horizontal scrolling, visible 2 px `:focus` rings, and `prefers-reduced-motion`.

## 3. Implementation Plan
1. Upgrade `news-aggregator/newsagg/gui.py` and `savings-finder/savfind/gui.py` with Design Playbook `COLORS`, `font_scale()`, `qss()`, top header bar with Theme Toggle, synced Settings combo, and calm Donate cards.
2. Upgrade `news-aggregator/newsagg/page.py` and `savings-finder/savfind/page.py` with Light/Dark CSS variables, `#theme-toggle` button, `:focus-visible`, and `prefers-reduced-motion`.
3. Compile-check and run the 14-point visual gate on both apps.

## 4. Verification & 14-Point Design Playbook Gate
- Run `python3 -m py_compile` on both packages.
- Run headless PyQt6 + Xvfb gate capturing Light & Dark screenshots at 320 px (400% zoom), 375 px, 768 px, 1280 px, 1440 px, 200% text scaling, and keyboard focus check for News Aggregator and Savings Finder.
- Visually inspect screenshots and save them in `docs/screenshots/design-playbook-gate/`.
- Run secrets scan.

## 5. Rollback & Release Gate
- Changes live solely on branch `design-playbook-redesign` in `venuspcs/free-ai-bots`.
- Open a PR for Richard's review; do not merge or publish.
