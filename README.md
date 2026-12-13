# Enamel

A human-first design system, design-brief interpreter, and zero-dependency
anti-AI-slop skill suite for colorful handwritten-CSS websites and quiet native
apps.

Named after **enamel** — the smooth, luminous outer layer of a human tooth and
the classic craft medium of solid, opaque paint. Bold daylight color on the
surface; durable, honest structure underneath.

## Install

```bash
# Full suite (skills.sh / Cursor / Codex / Antigravity / Gemini CLI)
npx skills add <your-github-username>/enamel

# Or install a focused sub-skill
npx skills add <your-github-username>/enamel --skill enamel-web
npx skills add <your-github-username>/enamel --skill enamel-app
npx skills add <your-github-username>/enamel --skill enamel-copy
```

Also includes `.claude-plugin/` manifests for Claude Code plugin marketplaces.

## What Makes Enamel Different

1. **Interprets user prompts in design terms** ([interpret.md](skills/enamel/references/interpret.md)) — Translates plain requests into a 5-line design brief (mode, physical/human metaphor, palette, visual hierarchy, copy cut) before writing code.
2. **True Web + Native Mobile parity** — Two explicit modes: **Showcase** (handwritten fluid CSS, zero Tailwind utility walls) and **Utility** (Jetpack Compose, SwiftUI, Flutter, React Native).
3. **Mathematical pigment color** — 5 WCAG-verified palettes (`sunlit`, `ceramic`, `botanical`, `maritime`, `night-paper`) checked against pure-Python OKLCH matte chroma ceilings.
4. **Mute-button copy & pre-AI naming** — Hard word budgets, zero decorative `// EYEBROW` labels, and single real-world nouns over `[Vibe]+[Tech]` AI compounds.

## CLI Tools (Zero External Dependencies)

### Compile Tokens & `DESIGN.md`

```bash
python3 skills/enamel/scripts/compile_tokens.py --list
python3 skills/enamel/scripts/compile_tokens.py --palette sunlit --mode showcase --out ./theme
```

Generates `enamel.css`, `EnamelTheme.kt` (Compose), `EnamelTheme.swift`
(SwiftUI), `enamel_theme.dart` (Flutter), `enamelTheme.ts` (React Native), and
`DESIGN.md`.

### Audit Web & Native Code

```bash
python3 skills/enamel/scripts/audit.py ./src --mode auto
python3 skills/enamel/scripts/audit.py --check-palettes
python3 skills/enamel/scripts/audit.py ./src --sarif
```

Checks OKLCH synthetic neon colors, WCAG 2.1 contrast, gradient headlines,
chromatic glow shadows, fixed-width Tailwind box traps, utility-class walls,
subtitle bloat, AI buzzwords/compound names, and native Compose/SwiftUI/Flutter
chrome gradients.

## Interactive Showcase

Open [docs/index.html](docs/index.html) locally (or enable GitHub Pages on
`/docs`) to test all 5 palettes, the Design Brief Interpreter, and live token
exports—built in pure handwritten CSS that passes its own audit.

## Structure

```text
enamel/
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── docs/
│   └── index.html                  # GitHub Pages interactive showcase
├── skills/
│   ├── enamel/
│   │   ├── SKILL.md
│   │   ├── data/palettes.json      # 5 WCAG + OKLCH verified palettes
│   │   ├── references/
│   │   │   ├── interpret.md        # Human prompt -> 5-line Design Brief
│   │   │   ├── color.md
│   │   │   ├── copy.md
│   │   │   ├── web.md
│   │   │   └── app.md
│   │   ├── scripts/
│   │   │   ├── compile_tokens.py   # CSS, Compose, SwiftUI, Flutter, RN, DESIGN.md
│   │   │   └── audit.py            # OKLCH, WCAG, web, copy & native linter
│   │   └── examples/
│   │       ├── before-after.html
│   │       ├── utility-compose.kt
│   │       └── utility-swiftui.swift
│   ├── enamel-web/SKILL.md
│   ├── enamel-app/SKILL.md
│   └── enamel-copy/SKILL.md
├── ROADMAP.md
└── LICENSE
```

## License

MIT
