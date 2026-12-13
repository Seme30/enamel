# Enamel

An unconstrained, human-first design skill, Design Brief Interpreter, and zero-dependency anti-AI-slop auditor.

Named after **enamel** — the translucent, sunlit outer armor of a human tooth and the vitreous glaze fired onto ceramic. Joyful daylight pigment on the surface; honest, luminous craft underneath.

## Install

```bash
# Full suite (skills.sh / Cursor / Codex / Antigravity / Gemini CLI)
npx skills add <your-github-username>/enamel

# Or install a focused lens
npx skills add <your-github-username>/enamel --skill enamel-web
npx skills add <your-github-username>/enamel --skill enamel-copy
npx skills add <your-github-username>/enamel --skill enamel-native
```

Also ships `.claude-plugin/` manifests for Claude Code marketplaces.

## What Enamel Does

1. **Interprets user intent in design terms** ([interpret.md](skills/enamel/references/interpret.md)) — Translates any plain-language request into a 5-line Design Brief (`Posture`, `Physical Metaphor`, `Spatial Architecture`, `Light & Pigment`, `Copy Cut`) before writing a single line of code.
2. **Breaks out of rigid box-and-grid templates** ([space.md](skills/enamel/references/space.md)) — Six unconstrained spatial architectures (*Sunlit Atelier Table*, *Z-Plane Editorial Collage*, *Pinned Spatial Journey*, *Orbital Field*, *Specimen Wall*, *Diagonal Ribbon*) with genuine negative space (*ma*), organic overlap, and floating tactile objects.
3. **Blissful daylight pigment & porcelain glaze** ([color.md](skills/enamel/references/color.md)) — The 60 / 25 / 12 / 3 natural color ratio and real optical surface luster (soft sunlit sheen, inset lip glint, warm umber shadow) instead of dark-mode neon slop. Five WCAG-verified starter studies (`sunlit`, `kiln`, `garden`, `coast`, `dusk`) are included as starting points, not cages.
4. **Mute-button copy & pre-AI naming** ([copy.md](skills/enamel/references/copy.md)) — Start silent, earn every word, delete decorative eyebrows and hype buzzwords, and name products with single real-world nouns.
5. **Core first, platform adapters optional** — The core skill stays pure and framework-agnostic; optional CSS and native mobile adapters (`Compose`, `SwiftUI`, `Flutter`, `React Native`) live neatly under `skills/enamel/adapters/` for projects that explicitly ask for them.

## CLI Tools (Pure Python, Zero Dependencies)

### Audit Web, Copy, Palettes & Optional Native Code

```bash
python3 skills/enamel/scripts/audit.py ./src --mode auto
python3 skills/enamel/scripts/audit.py --check-palettes
python3 skills/enamel/scripts/audit.py ./src --sarif
```

Precision checks: lightness- and chroma-aware OKLCH synthetic neon detection, WCAG 2.1 contrast verification, gradient headlines, alpha-aware chromatic neon glows, utility-class walls, decorative eyebrows, AI buzzwords and `[Vibe]+[Tech]` compound names, and (when `--mode native` or native source files are audited) native mobile chrome gradients. Inline exceptions are supported with `enamel-ignore`.

### Optional Token Compiler

```bash
python3 skills/enamel/adapters/compile_tokens.py --list
python3 skills/enamel/adapters/compile_tokens.py --palette sunlit --out ./theme
python3 skills/enamel/adapters/compile_tokens.py --palette kiln --targets css design-md compose swiftui --out ./theme
```

Defaults to `enamel.css` and `DESIGN.md`; pass `--targets` explicitly to emit `compose`, `swiftui`, `flutter`, or `rn`.

## Interactive Showcase

Open [docs/index.html](docs/index.html) (or publish `/docs` with GitHub Pages) to experience Enamel's unconstrained floating spatial craft: a Z-plane editorial opening with sunlit human & porcelain studio photography, an interactive draggable **Sunlit Atelier Table**, live glazed palette switching, and a working **Design Brief Interpreter**.

## Structure

```text
enamel/
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── docs/
│   ├── index.html                           # Unconstrained floating studio showcase
│   ├── worlds/                              # 6 distinct live worlds (Astrolabe, Silt, Canopy, Rust, Fathom, Cirrus)
│   └── assets/                              # Sunlit porcelain, human & world studio imagery
├── skills/
│   ├── enamel/
│   │   ├── SKILL.md                         # Universal core design skill
│   │   ├── data/palettes.json               # 5 WCAG + OKLCH verified pigment studies
│   │   ├── references/
│   │   │   ├── interpret.md                 # Plain request -> 5-line Design Brief
│   │   │   ├── space.md                     # 6 unconstrained spatial architectures
│   │   │   ├── color.md                     # 60/25/12/3 pigment + porcelain glaze optics
│   │   │   └── copy.md                      # Mute-button copy & pre-AI naming
│   │   ├── scripts/
│   │   │   └── audit.py                     # Zero-dependency OKLCH, WCAG & anti-slop auditor
│   │   ├── adapters/                        # Optional platform layer
│   │   │   ├── web-css.md
│   │   │   ├── native-mobile.md
│   │   │   ├── compile_tokens.py
│   │   │   └── examples/
│   │   │       ├── quiet-compose.kt
│   │   │       └── quiet-swiftui.swift
│   │   └── examples/
│   │       └── before-after.html
│   ├── enamel-web/SKILL.md
│   ├── enamel-copy/SKILL.md
│   └── enamel-native/SKILL.md
└── LICENSE
```

## License

MIT
