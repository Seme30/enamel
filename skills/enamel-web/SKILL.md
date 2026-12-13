---
name: enamel-web
description: >-
  Handwritten semantic CSS and full-bleed colorful web design without Tailwind
  utility walls or AI-slop gradients. Use when designing or redesigning landing
  pages, product homepages, portfolios, or editorial websites.
---

# Enamel Web (Showcase Mode)

Build marketing and editorial sites that feel crafted by a human designer:
pure handwritten CSS, matte daylight pigments, fluid viewport rhythm, and real
product media with minimal text.

## Rules

1. **No Tailwind box grids on showcase pages.** Write semantic CSS with named
   pigment variables (`--enamel-ground`, `--enamel-hero`, `--enamel-ink`,
   `--enamel-anchor`). Avoid `max-w-7xl mx-auto` wrappers and 10-class utility
   strings.
2. **Full-bleed bands.** Let sections span `width: 100%` with `clamp()` display
   type (`line-height: 0.96; letter-spacing: -0.04em`), `vw` side padding, and
   curved SVG waves or clean color boundaries between bands.
3. **Joyful, flat daylight color.** Pick one palette from
   [../enamel/data/palettes.json](../enamel/data/palettes.json) (`sunlit`,
   `ceramic`, `botanical`, `maritime`, `night-paper`). Give each vessel or arch
   one solid matte pigment—never gradient headlines or colored glow shadows.
4. **Tactile vessels over bento cards.** Use expanding color arches for looping
   product clips, gently tilted real screenshots that straighten on hover, and
   compact sticker orbs for single concrete measurements (`12 MB -> 1.4 MB`).
5. **Zero filler copy.** 2–5 word hero headline, optional 6–8 word whisper,
   1–2 word feature labels.

## Commands

Compile CSS tokens + `DESIGN.md`:
```bash
python3 ../enamel/scripts/compile_tokens.py --palette sunlit --mode showcase --targets css design-md --out ./src/styles
```

Audit web source before shipping:
```bash
python3 ../enamel/scripts/audit.py ./src --mode web
```

See [../enamel/references/web.md](../enamel/references/web.md) and
[../enamel/references/color.md](../enamel/references/color.md) for full patterns.
