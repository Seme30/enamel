---
name: enamel
description: >-
  Human-first design system and anti-AI-slop craft for websites and native apps.
  Use when designing, building, or redesigning landing pages, web apps, mobile
  apps (Android Compose, iOS SwiftUI, React Native, Flutter), color palettes,
  CSS layouts, or UI copy so interfaces feel colorful, straightforward, and
  human-made instead of template-generated AI slop.
---

# Enamel

Enamel is a design approach for interfaces that feel made by a person: solid,
opaque color like enamelware paint, fluid layouts written by hand, and copy that
stops talking the moment the user understands.

## Pick the Mode First

Every screen serves one of two jobs. Do not mix them.

1. **Web / Showcase** — Marketing pages, product homes, editorial sites.
   Joyful, colorful, full-bleed bands using matte physical pigments.
   Read [references/web.md](./references/web.md).
2. **App / Utility** — Mobile and desktop software where users do work.
   Quiet paper/desk ground, one steady primary color, one earned accent.
   The user's own content supplies the richness.
   Read [references/app.md](./references/app.md).

## Five Non-Negotiable Rules

### 1. Solid Pigment, Never Synthetic Gradients
Use colors you could buy in a tube of gouache or enamel paint and see in
daylight. Never use multi-stop neon gradients, gradient headline text, or
colored glow shadows to fake depth.
See [references/color.md](./references/color.md).

### 2. Cut Every Subtitle First
Language models over-explain because text is cheap. Delete eyebrow labels
(`// FEATURES`), ALL-CAPS pills, hero paragraphs, and helper text under obvious
buttons. Only add a word back if a user genuinely cannot predict what happens
when they tap.
See [references/copy.md](./references/copy.md).

### 3. Show the Real Thing
Prefer real screenshots, real looping product clips, and real sample data over
abstract 3D blobs, stock illustrations, or feature-icon cards explaining what a
button does.

### 4. Write Fluid CSS by Hand (Web)
Skip Tailwind utility walls and fixed `max-w-7xl mx-auto` card grids on
marketing and editorial sites. Write semantic CSS with human-named custom
properties (`--cream`, `--sun`, `--cobalt`, `--ink`), full-bleed `width: 100%`
bands, and `clamp()` / `vw` rhythm.
See [references/web.md](./references/web.md).

### 5. Use Pre-AI Names
Do not invent two-word `[Vibe]+[Tech]` compounds (`SunlitCraft`, `LuminaFlow`,
`AuraUI`, `NexusKit`) for products, sections, themes, or tokens. Name things
with one plain real-world noun (material, place, tool, or action).
See [references/copy.md](./references/copy.md).

## Workflow

1. **Choose mode** — Showcase (Web) or Utility (App).
2. **Define 6–10 named pigment tokens** before writing layout code. Verify light
   and dark contrast without gradients or neon accents.
3. **Draft the layout with real media and bare labels first** — zero subtitles,
   zero decorative badges, zero filler cards.
4. **Build in clean semantic CSS (web) or native platform primitives (app)** —
   no 4px colored side stripes, no glowing borders, no unprompted glassmorphism.
5. **Run the Enamel audit** on the files you changed:
   ```bash
   python3 ./scripts/audit.py <target-dir>
   ```
6. **Human check** — open the rendered UI (or [examples/before-after.html](./examples/before-after.html)
   for visual calibration) and remove any element that cannot explain its job in
   five words.
