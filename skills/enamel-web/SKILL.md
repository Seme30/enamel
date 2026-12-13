---
name: enamel-web
description: Unconstrained web design lens for the Enamel design system. Use when designing websites, landing pages, portfolios, monographs, or web apps without rigid utility-grid box traps, stacked-band templates, or synthetic AI color slop.
---

# Enamel Web — Unconstrained Spatial Web Craft

A focused web lens for the core `enamel` design system. Use it whenever a user asks for a website, landing page, interactive editorial, studio showcase, or browser tool.

## Required Sequence

1. **Interpret the prompt first** using `../enamel/references/interpret.md`. Write the 5-line Design Brief (`Posture`, `Metaphor`, `Spatial Architecture`, `Light & Pigment`, `Copy Cut`) before writing HTML or CSS.
2. **Choose a Spatial Architecture** from `../enamel/references/space.md` (Sunlit Atelier Table, Z-Plane Editorial Collage, Pinned Spatial Journey, Orbital Field, Specimen Wall, or Diagonal Ribbon). Never default to stacked horizontal stripes or identical 3-column card grids.
3. **Color with pigment and daylight** using `../enamel/references/color.md` (60% warm daylight ground, 25% glaze pigment, 12% deep ink, 3% sunlit spark) and real porcelain specular optics instead of synthetic neon glows.
4. **Write handwritten CSS** following `../enamel/adapters/web-css.md`:
   - Zero utility-class walls (`class="..."` soup).
   - Fluid viewport spacing (`clamp()`, `vw`, `dvh`) — never trap full-bleed canvases inside `max-w-7xl mx-auto` boxes.
   - Asymmetric overlap, organic radii, and physical light (radial sheen + inset glaze rim + warm umber shadow).
   - Every floating or spatial desktop composition degrades cleanly into an intentional tactile stack below `860px` and respects `prefers-reduced-motion`.
5. **Cut copy to the bone** using `../enamel/references/copy.md`.
6. **Verify** with:
   ```bash
   python3 skills/enamel/scripts/audit.py <target> --mode web
   ```

## Hard Prohibitions

- No stacked horizontal marketing bands copied from boilerplate SaaS templates.
- No decorative `// EYEBROW` tags, gradient headlines, neon box glows, or stock 3-column feature grids.
- No recycled layout skeletons across unrelated projects — let the Design Brief invent the space.
