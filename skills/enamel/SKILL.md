---
name: enamel
description: >-
  Unconstrained, human-first design philosophy and anti-AI-slop craft.
  Use when designing, building, or redesigning websites, digital products,
  color palettes, spatial layouts, visual craft, or UI copy so interfaces feel
  joyful, sculptural, straightforward, and unmistakably made by a human rather
  than generated from rigid templates.
---

# Enamel

Enamel is a human-first design craft named after natural tooth enamel and
kiln-fired ceramic glaze: smooth, luminous, joyful color on the surface;
honest, durable structure underneath.

Enamel is **not** a fixed layout template. Never repeat the same stacked
sections, rows, or columns across projects. Interpret each request from human
nature, physical light, and unconstrained space.

## Step 1: Interpret the Request in Design Terms

Before writing code, read [references/interpret.md](./references/interpret.md)
and write a concise **5-Line Creative Brief**:

1. **Posture** — Two continuous axes (not a rigid binary):
   *Expressive ↔ Instrumental* and *Sculptural/Tactile ↔ Crisp/Quiet*.
2. **Physical Metaphor** — One tangible material, natural form, or human ritual
   that gives the work its geometry, light, and motion.
3. **Spatial Architecture** — Pick an unconstrained topology from
   [references/space.md](./references/space.md) (Atelier Table, Z-Plane Collage,
   Pinned Depth Stage, Specimen Wall, Orbital Field, Horizon Drift, or Quiet
   Workbench). Never default to stacked rectangular rows and columns.
4. **Light & Pigment** — Unify color under one real-world light temperature
   ([references/color.md](./references/color.md) and optional starter studies in
   [data/palettes.json](./data/palettes.json)).
5. **Copy Cut** — Start silent, earn every word
   ([references/copy.md](./references/copy.md)).

## Five Pillars of Enamel Craft

1. **Unconstrained Space:** Treat the viewport as a physical room, gallery
   wall, or studio table—not a vertical stack of `max-w-7xl` boxes. Use Z-depth,
   overlap, negative space (*ma*), floating objects, and organic drift.
2. **Blissful Daylight Pigment & Sculptural Light:** Colorful does not mean
   neon AI slop. Use mineral and gouache pigments unified by real sunlight,
   layered warm shadows, and subtle porcelain specular luster—never electric
   purple-cyan text gradients or laser glow shadows.
3. **Real Tactile Artifacts:** Prefer sunlit photography, sculptural 3D-lit
   forms, living typography, and real user content over flat cartoon clipart or
   icon-plus-paragraph feature cards.
4. **Mute-Button Copy:** Delete decorative `// EYEBROW` labels, ALL-CAPS hype
   pills, and helper subtitles under obvious controls. Keep honest prose only
   where the subject genuinely invites reading.
5. **Pre-AI Naming:** Name products, themes, and classes with single grounded
   real-world nouns (`Enamel`, `Kiln`, `Loom`, `Folio`) instead of two-word
   `[Vibe]+[Tech]` compounds (`LuminaFlow`, `AuraUI`, `NexusKit`).

## Workflow

1. **Write the 5-Line Creative Brief** ([references/interpret.md](./references/interpret.md)).
2. **Choose a spatial composition** that fits the subject—never recycle a
   previous layout ([references/space.md](./references/space.md)).
3. **Craft tactile light, pigment, and typography by hand**—skip Tailwind
   utility walls on expressive web work.
4. **Optional platform adapters:** Only when exporting tokens or targeting
   specific mobile/web frameworks, load [adapters/web-css.md](./adapters/web-css.md)
   or [adapters/native-mobile.md](./adapters/native-mobile.md), or run
   `./adapters/compile_tokens.py`.
5. **Audit against real AI slop** (never blocks sculptural lighting or genuine
   editorial prose):
   ```bash
   python3 ./scripts/audit.py <target-dir>
   ```
6. **Human check** — inspect the rendered view, verify every element earns its
   space, and ensure nothing feels boxed into a generic grid.
