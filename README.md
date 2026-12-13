# Enamel

A human-first design system and agent skill for colorful websites and quiet,
straightforward apps—without AI-slop gradients, fixed-width utility boxes, or
over-explained copy.

Named after **enamel** (enamelware paint & the outer layer you touch): opaque,
solid, daylight color on the surface, nothing artificial underneath.

## Two Modes

- **Web / Showcase** — Pure handwritten CSS, full-bleed fluid bands, matte
  physical pigments (`--cream`, `--sun`, `--sky`, `--rose`, `--sage`,
  `--cobalt`), real media, minimal labels.
- **App / Utility** — Quiet paper/ivory ground, crisp cards, hairline borders,
  one steady primary color, one earned accent. Content speaks; chrome whispers.

## Five Rules

1. **Solid pigment, never synthetic gradients.**
2. **Cut every subtitle first.** Only add words when a human would hesitate.
3. **Show the real thing.** Real screenshots and clips beat icon-plus-paragraph cards.
4. **Fluid handwritten CSS.** Skip fixed `max-w-7xl mx-auto` Tailwind grids on showcase sites.
5. **Pre-AI names.** Single real nouns over two-word `[Vibe]+[Tech]` compounds.

## Install as an Agent Skill

Once published to GitHub:

```bash
npx skills add <your-github-username>/enamel
```

Or copy `skills/enamel` directly into `.agents/skills/enamel` (workspace) or
`~/.agents/skills/enamel` (global).

## Run the Slop Auditor

```bash
python3 skills/enamel/scripts/audit.py path/to/your/app
```

Flags gradient headline text, chromatic glow shadows, fixed-width Tailwind box
traps, `// EYEBROW` labels, thick colored card side-stripes, over-explained AI
buzzwords, and synthetic native-app chrome gradients.

## Structure

```text
enamel/
├── README.md
├── ROADMAP.md
├── LICENSE
└── skills/
    └── enamel/
        ├── SKILL.md
        ├── references/
        │   ├── color.md
        │   ├── copy.md
        │   ├── web.md
        │   └── app.md
        ├── examples/
        │   └── before-after.html
        └── scripts/
            └── audit.py
```

## License

MIT
