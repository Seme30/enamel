# Blissful Color & Sculptural Daylight

AI models make two opposite color mistakes: either **synthetic RGB neon slop**
(electric purple-cyan gradients, laser glow shadows, `#06091A` sci-fi dark
mode), or **flat, lifeless vector clipart** trying too hard to avoid gradients.

Enamel achieves **joyful, blissful, dimensional color** by grounding every
choice in **physical light on real materials**: kiln-fired ceramic glaze,
sunlit porcelain enamel, gouache on cotton paper, warm skin, and raw clay.

---

## The 60 / 25 / 12 / 3 Blissful Proportion Law

You can use rich, uplifting color without visual chaos when proportions follow
painters and ceramicists (Matisse, Hockney, Noguchi, Gio Ponti, Dieter Rams):

- **60% Quiet Sunlit Ground (*Ma*):** Warm porcelain, chalk, linen, or warm
  charcoal—uncluttered breathing space that makes neighboring color sing
  (Albers' *simultaneous contrast*).
- **25% Living Daylight Pigments:** 2–4 joyful pigments unified under **one
  shared daylight temperature** (warm morning sun or crisp coastal light).
- **12% Deep Structural Ink & Anchor:** Rich warm ink (`#1E1A17`) plus one deep
  mineral anchor (cobalt, terracotta, forest, deep navy) carrying authority and
  high readability.
- **3% Radiant Glint / Tactile Signal:** Pure sunlit specular lip highlight +
  one vivid interactive accent (like a Dieter Rams physical switch).

---

## Physical Light vs. Synthetic AI Slop

**Do NOT confuse realistic optical modeling with AI slop gradients.**
Real tooth enamel and glazed ceramics have subtle 3D curvature, specular
sheen, and warm cast shadows.

### Celebrated: Physical Optical Glaze (Allowed & Encouraged)
- **Single directional studio light** (~135° upper-left morning window)
- **Soft porcelain sheen:** Subtle radial light lift (`rgba(255, 253, 248, 0.48)`
  fading to `0`) over a solid mineral pigment
- **Glazed lip glint & underside curve:** Delicate `inset` white top highlight +
  gentle warm underside shading
- **Warm umber layered shadows:** Tight contact shadow + soft wide ambient
  shadow tinted with warm brown/ochre (`rgba(56, 38, 22, 0.10)`), never muddy
  pure black
- **Grain only for print subjects:** a `3–4%` paper grain belongs to subjects
  that are themselves printed or made of paper (a letterpress, a zine, an
  archive). A noise overlay on every page is now a common AI tell; most
  pages need none

```css
.enamel-piece {
  background:
    radial-gradient(120% 90% at 24% 18%, rgba(255, 253, 248, 0.50) 0%, rgba(255, 253, 248, 0) 58%),
    var(--pigment);
  box-shadow:
    inset 0 1.5px 1px rgba(255, 255, 255, 0.72),
    inset 0 -3px 6px rgba(42, 30, 20, 0.08),
    0 2px 4px rgba(56, 38, 22, 0.08),
    0 16px 34px -8px rgba(56, 38, 22, 0.14);
}
```

### Banned: Synthetic AI Slop Color Habits
- **Gradient headline text:** `background-clip: text` with multi-color rainbow
  or indigo-to-cyan fills
- **Electric RGB neon chrome:** Luminous cyan (`#00F0FF`), electric magenta
  (`#FF00FF`), or glowing purple-indigo (`#6366F1 -> #06B6D4`) on dark slate
- **Laser glow shadows:** High-opacity chromatic `box-shadow: 0 0 40px rgba(59, 102, 246, 0.4)`
- **Midnight-blue sci-fi dark mode:** `#06091A` or `#0F172A` backgrounds paired
  with glowing neon borders

---

## Role Guardrail: `--enamel-anchor` vs. `--enamel-accent`

- Use **`--enamel-anchor`** for primary buttons, links, active states, and readable colored text on `--enamel-ground` or `--enamel-paper` (always verified `>= 4.5:1`).
- Use **`--enamel-accent`** as a **tactile fill, dot, switch, or surface** paired with `--enamel-on-accent` text—never as small body text directly on light `--enamel-ground` (warm marigold/ochre accents shine as solid glazed fills, not thin text strokes).

---

## Starter Pigment Studies (14 Verified Worlds — Not a Rigid Cage)

See [../data/palettes.json](../data/palettes.json) for **18 WCAG 2.1 AA + OKLCH verified pigment studies** (**Sunlit**, **Kiln**, **Garden**, **Coast**, **Dusk**, **Astrolabe**, **Silt**, **Canopy**, **Rust**, **Fathom**, **Cirrus**, **Amber**, **Placard**, **Baize**, **Chalk**, **Fjord**, **Ledger**, **Signal**) plus their declarative `material_optics` lighting signatures. Treat them as starting studies—or mix a bespoke palette for your subject and verify contrast and daylight chroma with `scripts/audit.py`.
