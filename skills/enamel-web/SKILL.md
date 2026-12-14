---
name: enamel-web
description: >-
  Unconstrained HTML/CSS, React, and Tailwind web design lens for Enamel. Use
  when building websites, landing pages, portfolios, monographs, exhibitions,
  dark-mode astronomy/industrial worlds, floating navigation (docks, spines,
  compasses, pennants), porcelain CSS luster, serif typography, or draggable
  spring motion without rigid grid box traps or AI neon slop. Do not use for
  backend services, print CSS bugfixes, or pure JS logic debugging.
license: MIT
compatibility: Zero-dependency web craft lens; Python 3.10+ stdlib only for optional brief.py and audit.py CLI tools.
metadata:
  author: Arkias
  version: "2.4.0"
  repository: https://github.com/Seme30/enamel
  category: web-design
---

# Enamel Web — Unconstrained Spatial Web Craft

A focused web lens for the core `enamel` design system. Use it whenever a user asks for a website, landing page, interactive editorial, studio showcase, or browser tool.

> **Running the scripts:** run every command from the user's project root. `<enamel>` stands for the folder holding the core `enamel` skill's `SKILL.md` (for example `~/.claude/skills/enamel`), which is `../enamel` next to this skill. Substitute the real path; never `cd` into the skill folder, and always write `ENAMEL.md` to the project root. On Windows, use `py -3` wherever a command says `python3`.

## Required Sequence

1. **Check or create `ENAMEL.md` first:** If `ENAMEL.md` exists at the repo root, load it so visual decisions stay consistent. Otherwise run `python3 <enamel>/scripts/brief.py "<request>" --write ./ENAMEL.md` (add `--utility-css` if the user wants Tailwind or the codebase already uses it) (or follow `../enamel/references/interpret.md`). If it reports an **open brief** (no preset fits the subject), fill every `TODO(enamel)` marker in `ENAMEL.md` from the subject and its audience, then re-run `--check` until it passes. Never substitute a preset you were not given.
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
6. **Verify** with:
   ```bash
   python3 <enamel>/scripts/audit.py <target> --mode web --strict
   ```
   A clean audit is not the finish line. Run the Sameness Check in
   `../enamel/references/polish.md` on the rendered page before calling it done.

## Hard Prohibitions

- No stacked horizontal marketing bands copied from boilerplate SaaS templates.
- No decorative `// EYEBROW` tags, gradient headlines, neon box glows, `transition: all`, or stock 3-column feature grids.
- No single-page homepage-only stubs when migrating a multi-page site — every route, modal/form, navigation item, and footer destination must work with zero dead anchors or 404s.
- No recycled layout skeletons across unrelated projects — let `ENAMEL.md` invent the space.
