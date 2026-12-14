---
name: enamel-polish
description: >-
  Surgical de-slop, critique, steering, accessibility, and visual hardening lens
  for existing websites, React/Tailwind components, and UI codebases. Use when
  asked to critique, audit, de-slop, fix vibe-coded or AI-slop SaaS screens,
  calm down, sculpt, relight, unbox, fix jerky animations, reduced-motion,
  focus-visible, or run desktop/mobile visual QA. Do not use for backend APIs,
  database migrations, DevOps, or non-UI logic bugs.
license: MIT
compatibility: Zero-dependency refinement lens; Python 3.10+ stdlib only for optional audit.py Craft Score and baseline deltas.
metadata:
  author: Arkias
  version: "2.4.0"
  repository: https://github.com/Seme30/enamel
  category: ui-audit
---

# Enamel Polish — Critique, De-Slop & Harden Existing UI

A focused refinement and visual QA lens for the `enamel` design system. Use it
whenever you are **improving an existing screen or codebase** rather than
starting from a blank canvas.

> **Running the scripts:** run every command from the user's project root. `<enamel>` stands for the folder holding the core `enamel` skill's `SKILL.md` (for example `~/.claude/skills/enamel`), which is `../enamel` next to this skill. Substitute the real path; never `cd` into the skill folder, and always write `ENAMEL.md` to the project root. On Windows, use `py -3` wherever a command says `python3`.

## Required Sequence

1. **Route, Flow & Baseline Inventory First:**
   - For any existing site or multi-page app migration, inventory **every route, navigation item, modal/form flow, and footer column** before editing (see `../enamel/references/polish.md#multi-page-site-migration--shell-parity`). Never stop at the homepage or replace a real multi-column footer with a 1-line stub.
   - Run the Enamel auditor to capture baseline findings. The Craft Score is a floor, not a grade: it only says no *known* anti-pattern was found. A page can score 100 and still look generated, so judge the result by eye against the subject, never by the number.
   ```bash
   python3 <enamel>/scripts/audit.py <target> --json > ./.enamel-before.json
   ```
2. **Present the 5-Dimension Critique Card** (when asked to critique or review)
   from `../enamel/references/polish.md`, including the **Physical World
   Coherence** check (light angle, shadow tint, motion material, and type voice).
3. **Load or Create `ENAMEL.md` (with Site Map):** Check if `ENAMEL.md` exists at the repo root.
   If missing, generate persistent project memory with
   `python3 <enamel>/scripts/brief.py "<product>" --routes "Home:index.html, ..." --write ./ENAMEL.md`
   so every migrated page shares one unified token system, navigation shell, and full editorial footer.
   If it reports an **open brief** (no preset fits the subject), fill every `TODO(enamel)` marker in `ENAMEL.md` from the subject and its audience, then re-run `--check` until it passes. Never substitute a preset you were not given.
4. **Pick 1–2 Surgical Steering Verbs** from `../enamel/references/polish.md`:
   - `deslop` — strip neon gradients, laser glows, `transition: all`, hype pills,
     `// EYEBROW` tags, and bare `Inter`/`Roboto` display fonts.
   - `unbind` — replace stacked 3-column bento cages with an unconstrained
     topology (`../enamel/references/space.md`) and a fitting floating nav.
   - `sculpt` — lift flat, timid UIs with `4:1–10:1` display scale contrast,
     directional porcelain light sheen, and a strong sculptural focal point.
   - `relight` — unify under one physical light temperature and 60/25/12/3
     mineral pigment (`../enamel/references/color.md`).
   - `distill` — cut redundant subtitles and AI marketing verbs (`../enamel/references/copy.md`).
   - `quiet` — shift daily utility tools toward *Quiet Workbench* (85%+ calm
     ground, `1px` hairlines, thumb-zone primary action).
   - `harden` — fix keyboard `:focus-visible`, `>= 44px` tap targets, safe-area
     insets, dialog focus traps, `prefers-reduced-motion`, and empty/error states.
5. **Prove Improvement & Visually Verify (Max 2 Passes):**
   - Compare against baseline:
     ```bash
     python3 <enamel>/scripts/audit.py <target> --baseline ./.enamel-before.json --strict
     ```
   - Inspect rendered desktop (`1440×900`) and mobile (`390×844`) views for
     zero overlap, zero clipping, and zero horizontal overflow.
   - Run the Sameness Check in `../enamel/references/polish.md`: name what
     came from the subject, cut interactions no user needs, and justify any
     cream/serif/brass/pastel-card default against `ENAMEL.md`.

## Hard Rules

- Never stop at the homepage on a site migration — cover every route, shared navigation shell (`aria-current="page"`), working modal/form, and complete editorial footer, repairing dead anchors or 404 legal links from the source site.
- Never break existing functional state, routes, or event handlers while refactoring presentation.
- Never replace one AI template with another—honor the project's physical metaphor.
- Cap visual fix loops at **2 bounded passes**.
