---
name: enamel-web
description: >-
  HTML/CSS, React, and Tailwind web design lens for Enamel that fits the
  design to the subject. Use when building websites, landing pages, company
  and multi-page sites, dashboards and web apps, portfolios, monographs,
  exhibitions, dark-mode worlds, navigation (plain top bars, or floating docks,
  spines and compasses for exploratory subjects), serif or sans typography, and
  spring motion without template grid boxes or AI neon slop. Do not use for
  backend services, print CSS bugfixes, or pure JS logic debugging.
license: MIT
compatibility: Zero-dependency web craft lens; Python 3.10+ stdlib only for optional brief.py and audit.py CLI tools.
metadata:
  author: Arkias
  version: "2.4.0"
  repository: https://github.com/Seme30/enamel
  category: web-design
---

# Enamel Web — Web Craft That Fits the Subject

A focused web lens for the core `enamel` design system. Use it whenever a user asks for a website, landing page, web app, dashboard, interactive editorial, studio showcase, or browser tool.

**Match the subject before anything else.** Most requests are things people use to get something done: a firm, a shop, a clinic, an agency, a dashboard, docs. Those get a plain top bar, clear editorial sections or a quiet workbench, readable type and fast pages. Floating navigation, Z-depth collages, porcelain luster and draggable objects are for subjects people come to explore (an exhibition, a museum, a portfolio, a game). When unsure, choose the plain option; `ENAMEL.md` records which one the subject called for.

> **Running the scripts:** run every command from the user's project root. `<enamel>` stands for the folder holding the core `enamel` skill's `SKILL.md` (for example `~/.claude/skills/enamel`), which is `../enamel` next to this skill. Substitute the real path; never `cd` into the skill folder, and always write `ENAMEL.md` to the project root. On Windows, use `py -3` wherever a command says `python3`.

## Required Sequence

1. **Check or create `ENAMEL.md` first:** If `ENAMEL.md` exists at the repo root, load it so visual decisions stay consistent. Otherwise run `python3 <enamel>/scripts/brief.py "<request>" --write ./ENAMEL.md` (add `--utility-css` if the user wants Tailwind or the codebase already uses it). If the request is not in English (Amharic, Afaan Oromo, Tigrinya, Japanese…), add `--gloss "<short English description of the subject>"`: matching is English-only, and the original text stays the Subject  (or follow `../enamel/references/interpret.md`). If it reports an **open brief** (no preset fits the subject), fill every `TODO(enamel)` marker in `ENAMEL.md` from the subject and its audience, then run `python3 <enamel>/scripts/brief.py --check ./ENAMEL.md --brief-only` until it passes (it also checks your colors meet 4.5:1). The full `--check` also requires every route file, so it passes once the pages exist. Never substitute a preset you were not given.
2. **Choose a Spatial Architecture, Shared Navigation & Editorial Footer** from `../enamel/references/space.md` (8 architectures; the interactive ones only for subjects people come to explore) and `../enamel/data/navigations.json` (a plain top bar by default, plus 8 floating paradigms for subjects people come to explore). Sections are fine; never default to the template sequence of identical bands and 3-column card grids. For multi-page sites or migrations, keep one shared `shell.css` (navigation with `aria-current="page"` + complete multi-column editorial footer) and migrate every route listed in `ENAMEL.md` — never stop at the homepage.
3. **Color, Type & Material Motion:**
   - Pigment & porcelain optics: `../enamel/references/color.md` + `../enamel/data/palettes.json` (18 WCAG/OKLCH verified studies).
   - Expressive non-slop typography: `../enamel/references/typography.md` + `../enamel/data/typography.json` (12 pairings; never Inter/Roboto display defaults).
   - Weighted physical motion & accessibility: `../enamel/references/motion.md` (zero `transition: all`, zero `scale(0)` reveals, pointer-capability hover gating, `:focus-visible`, `prefers-reduced-motion`).
4. **Write handwritten CSS** following `../enamel/adapters/web-css.md`:
   - Zero utility-class walls (`class="..."` soup), unless `ENAMEL.md` sets `utility_css=true` because the user asked for Tailwind or the codebase already uses it. Then write tidy Tailwind on the brief's tokens (see the Utility CSS setting in `web-css.md`).
   - Fluid viewport spacing (`clamp()`, `vw`, `svh`) — never trap full-bleed canvases inside `max-w-7xl mx-auto` boxes.
   - Graceful responsive collapse below `860px`.
5. **Cut copy to the bone** using `../enamel/references/copy.md`.
6. **Verify** from the project root with:
   ```bash
   python3 <enamel>/scripts/brief.py --check ./ENAMEL.md
   python3 <enamel>/scripts/audit.py . --brief ./ENAMEL.md --strict
   ```
   A clean audit is not the finish line. Run the Sameness Check in
   `../enamel/references/polish.md` on the rendered page before calling it done.

## Common Cases

- **No real photos yet:** use an honest placeholder with the final `width` and `height` (or `aspect-ratio`), a flat tone from the palette, and a plain caption saying what goes there (`Street front, 16:10`). Never hotlink stock photos, never use a blurred gradient pretending to be a photo, and never leave `placehold.co` or lorem ipsum in shipped pages.
- **Detail pages not in the nav** (one property, one agent, one article): put `aria-current="page"` only on the link to the exact current page. On a detail page, mark its parent section's nav link with `aria-current="true"` and add a breadcrumb back to the list.
- **Premium or luxury subjects:** luxury comes from restraint and real material, not decoration: large real photography, generous space, a confident display face at large sizes, few words, exact numbers (sizes, prices, dates), and slow quiet transitions. Avoid gold gradients, script fonts, glass panels and stock "luxury" copy (`exquisite`, `unparalleled`, `curated lifestyle`).
- **Data-heavy apps and dashboards:** a quiet workbench: a grouped side rail (section headings past ~8 pages, a Menu button on mobile) and no marketing footer, colors from [Data Screens](../enamel/references/color.md#data-screens), dense but readable tables (tabular numerals, right-aligned figures, sticky headers), one accent reserved for status and alerts, and charts with direct labels instead of legends where possible. Every table and chart needs real empty and error states, and a loading state wherever data actually loads; a static mockup can show one sample loading state instead of faking delays.
- **Many pages:** keep one `shell.css` and one shared header and footer; generating the pages from a small script is fine as long as the output is plain, valid HTML.

## Hard Prohibitions

- No stacked horizontal marketing bands copied from boilerplate SaaS templates.
- No decorative `// EYEBROW` tags, gradient headlines, neon box glows, `transition: all`, or stock 3-column feature grids.
- No single-page homepage-only stubs when migrating a multi-page site — every route, modal/form, navigation item, and footer destination must work with zero dead anchors or 404s.
- No recycled layout skeletons across unrelated projects — let `ENAMEL.md` invent the space.
