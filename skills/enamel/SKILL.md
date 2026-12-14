---
name: enamel
description: >-
  Unconstrained, human-first design philosophy, ENAMEL.md creative brief engine,
  and anti-AI-slop craft for HTML/CSS, React, Tailwind, and mobile products.
  Use when designing, building, or redesigning websites, landing pages, portfolios,
  dark mode, daylight color palettes, serif/sans typography, porcelain CSS luster,
  draggable spring motion, floating navigation, WCAG accessibility, or UI copy so
  interfaces feel sculptural and human rather than vibe-coded SaaS slop. Do not
  use for backend APIs, databases, DevOps, or non-UI code.
license: MIT
compatibility: Zero-dependency Markdown skill; Python 3.10+ stdlib only for optional scripts/brief.py, scripts/audit.py, and adapters/.
metadata:
  author: Arkias
  version: "2.4.0"
  repository: https://github.com/Seme30/enamel
  category: design-system
---

# Enamel

Enamel is a human-first design craft named after natural tooth enamel and
kiln-fired ceramic glaze: smooth, luminous, joyful color on the surface;
honest, durable structure underneath.

Enamel is **not** a fixed layout template. Never repeat the same stacked
sections, rows, or columns across projects. Interpret each request from human
nature, physical light, and unconstrained space.

## Five Pillars of Enamel Craft

1. **Space That Fits the Subject:** Things people use to get something done
   (firms, shops, clinics, dashboards, docs) get a plain top bar and clear
   editorial sections or a quiet workbench. Subjects people come to explore
   (exhibitions, portfolios, museums) may use Z-depth, overlap, floating
   objects and organic drift. Either way, never the stock stack of identical
   `max-w-7xl` bands.
2. **Blissful Daylight Pigment & Sculptural Light:** Colorful does not mean
   neon AI slop. Use mineral and gouache pigments unified by real sunlight,
   layered warm shadows, and subtle porcelain specular luster—never electric
   purple-cyan text gradients or laser glow shadows.
3. **Real Tactile Artifacts & Material Motion:** Prefer sunlit photography,
   sculptural 3D-lit forms, expressive typography, and weighted material physics
   over flat clipart, `transition: all`, or icon-plus-paragraph feature cards.
4. **Mute-Button Copy:** Delete decorative `// EYEBROW` labels, ALL-CAPS hype
   pills, and helper subtitles under obvious controls. Keep honest prose only
   where the subject genuinely invites reading.
5. **Pre-AI Naming:** Name products, themes, and classes with single grounded
   real-world nouns (`Enamel`, `Kiln`, `Loom`, `Folio`) instead of two-word
   `[Vibe]+[Tech]` compounds (`LuminaFlow`, `AuraUI`, `NexusKit`).

> **Running the scripts:** run every command from the user's project root. `<enamel>` stands for the folder holding the core `enamel` skill's `SKILL.md` (for example `~/.claude/skills/enamel`), the folder this file is in. Substitute the real path; never `cd` into the skill folder, and always write `ENAMEL.md` to the project root. On Windows, use `py -3` wherever a command says `python3`.

## Workflow

1. **Check Persistent Memory (`ENAMEL.md`):** If `ENAMEL.md` exists at the
   project root, load and honor it so color, type, navigation, and copy never
   drift across sessions. Validate anytime with `python3 <enamel>/scripts/brief.py --check ./ENAMEL.md`.
2. **Generate or Draft the 5-Line Creative Brief (+ Site Map):** For new work or site migrations, run
   `python3 <enamel>/scripts/brief.py "<user request>" --routes "Home:index.html, ..." --write ./ENAMEL.md` to query
   the offline registry (18 WCAG/OKLCH palettes, 12 font pairings, a plain top
   bar plus 8 floating navigations, 4 material optics profiles) and lock every migrated route, shared
   navigation shell, and editorial footer—never stop at the homepage on a site migration.
   If the request is not in English (Amharic, Afaan Oromo, Tigrinya, Japanese…), add `--gloss "<short English description of the subject>"`: matching is English-only, and the original text stays the Subject.
   `--write` refuses to replace an existing `ENAMEL.md`; add `--force` only when the user asks for a fresh brief (the old one is kept as `ENAMEL.md.bak`).
   If it reports an **open brief** (no preset fits the subject), fill every `TODO(enamel)` marker in `ENAMEL.md` from the subject and its audience, then run `python3 <enamel>/scripts/brief.py --check ./ENAMEL.md --brief-only` until it passes (it also checks your colors meet 4.5:1). The full `--check` also requires every route file, so it passes once the pages exist. Never substitute a preset you were not given.
3. **Build by Hand:** Compose unconstrained space, non-slop typography,
   sculptural light, and physical motion. Write handwritten CSS unless
   `ENAMEL.md` sets `utility_css=true` (the user asked for Tailwind, or the
   codebase already uses it); see [adapters/web-css.md](./adapters/web-css.md).
4. **Audit Against Real AI Slop** from the project root:
   ```bash
   python3 <enamel>/scripts/brief.py --check ./ENAMEL.md
   python3 <enamel>/scripts/audit.py . --brief ./ENAMEL.md --strict
   ```
5. **Human Visual Check:** Inspect desktop and mobile rendered views, confirm
   nothing clips or feels boxed into a generic grid, and verify every element
   earns its seat. Then run the
   [Sameness Check](./references/polish.md#sameness-check-before-either-pass):
   would this page look the same for a different subject, is any interaction
   there only because the skill suggested it, and are the cream/serif/brass/
   pastel-card defaults justified by the brief?

## Load On Demand (Progressive Disclosure)

| When You Need To… | Load / Run |
| --- | --- |
| Translate plain user words into a 5-Line Brief | [references/interpret.md](./references/interpret.md) · `<enamel>/scripts/brief.py` |
| Choose a spatial architecture (8 topologies) | [references/space.md](./references/space.md) |
| Pick a floating / non-topbar navigation paradigm (8 patterns) | [data/navigations.json](./data/navigations.json) |
| Calibrate 60/25/12/3 mineral pigment & porcelain optical light | [references/color.md](./references/color.md) · [data/palettes.json](./data/palettes.json) |
| Pair non-slop display/body/mono type & optical sizing | [references/typography.md](./references/typography.md) · [data/typography.json](./data/typography.json) |
| Choreograph material motion, drag springs & accessibility | [references/motion.md](./references/motion.md) |
| Critique, de-slop, steer, or harden an existing UI | [references/polish.md](./references/polish.md) |
| Cut AI copy bloat & choose pre-AI names | [references/copy.md](./references/copy.md) |
| Export CSS, `ENAMEL.md`/`DESIGN.md`, or native mobile tokens | [adapters/web-css.md](./adapters/web-css.md) · [adapters/native-mobile.md](./adapters/native-mobile.md) · `<enamel>/adapters/compile_tokens.py` |
| Export rules to Cursor, Copilot, Windsurf, Cline, Codex & Claude hook | `<enamel>/adapters/export_harness.py` |
