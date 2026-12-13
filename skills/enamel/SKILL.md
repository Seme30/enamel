---
name: enamel
description: >-
  Human-first design system, design-brief interpreter, and anti-AI-slop craft
  for websites and native apps. Use when designing, building, or redesigning
  landing pages, web apps, mobile apps (Android Compose, iOS SwiftUI, React
  Native, Flutter), color palettes, CSS layouts, DESIGN.md files, or UI copy so
  interfaces feel colorful, extraordinary, and human-made instead of
  template-generated AI slop.
---

# Enamel

Enamel is a design approach for interfaces that feel made by a person: solid,
opaque color like enamelware and tooth enamel, organic human-rooted forms
written by hand, and copy that stops talking the moment the user understands.

## Step 1: Interpret the Request in Design Terms

Never jump straight to code or stamp a single template onto every prompt. First
read [references/interpret.md](./references/interpret.md) and write a 5-line
**Enamel Brief** translating the user's plain-language intent into concrete
design decisions:

1. **Mode** — **Showcase (Web)** for colorful full-bleed storytelling
   ([references/web.md](./references/web.md)), or **Utility (App)** for quiet,
   content-first daily software ([references/app.md](./references/app.md)).
2. **Physical Metaphor** — One tangible material, craft object, or human/natural
   form that drives custom SVG silhouettes, vessels, and rhythm (never generic
   3D blobs or identical bento rectangles).
3. **Palette** — Choose from [data/palettes.json](./data/palettes.json)
   (`sunlit`, `ceramic`, `botanical`, `maritime`, `night-paper`) or a custom
   OKLCH-verified daylight pigment set ([references/color.md](./references/color.md)).
4. **Hierarchy** — What real media, specimen, or user content speaks first.
5. **Copy Cut** — Which eyebrows, badges, and subtitles you will refuse to write
   ([references/copy.md](./references/copy.md)).

## Five Non-Negotiable Rules

1. **Solid pigment, never synthetic gradients.** Matte daylight pigments with
   verified OKLCH chroma ceilings. No gradient headlines, no chromatic glow
   shadows, no neon dark-slate themes.
2. **Cut every subtitle first.** Delete `// EYEBROW` labels, ALL-CAPS pills,
   hero paragraphs, and helper text under obvious controls.
3. **Show the real thing.** Real screenshots, looping product clips, custom
   physical/anatomical SVG craft, and real user thumbnails beat icon-plus-text
   feature cards.
4. **Write fluid CSS by hand (web).** Skip Tailwind utility walls and fixed
   `max-w-7xl mx-auto` boxes on showcase sites. Use semantic CSS with `clamp()`,
   `vw` rhythm, and full-bleed `width: 100%` bands.
5. **Use pre-AI names.** Name products, themes, and components with one plain
   real-world noun (`Enamel`, `Carbon`, `Folio`) instead of two-word
   `[Vibe]+[Tech]` compounds (`LuminaFlow`, `AuraUI`, `SunlitCraft`).

## Workflow

1. **Write the 5-line Enamel Brief** ([references/interpret.md](./references/interpret.md)).
2. **Compile platform tokens & `DESIGN.md`** (CSS, Compose, SwiftUI, Flutter,
   React Native, `DESIGN.md`):
   ```bash
   python3 ./scripts/compile_tokens.py --list
   python3 ./scripts/compile_tokens.py --palette sunlit --mode showcase --out ./theme
   ```
3. **Build with real media, metaphor-driven shapes, and bare labels** — zero
   filler paragraphs, zero decorative badges.
4. **Run the Enamel audit** (pure Python stdlib: OKLCH neon guard, WCAG
   contrast, Tailwind box/utility-wall checks, copy bloat, native mobile checks):
   ```bash
   python3 ./scripts/audit.py <target-dir> --mode auto
   python3 ./scripts/audit.py --check-palettes
   ```
5. **Human check** — inspect the rendered UI (calibrate against
   [examples/before-after.html](./examples/before-after.html)) and delete any
   element that cannot explain its job in five words.
