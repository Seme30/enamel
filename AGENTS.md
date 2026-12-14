# AGENTS.md — Enamel Design Skill & Verification Repository

Read this file before modifying anything in this repository or applying Enamel to a user project.

## What This Repo Is

**Enamel** is an unconstrained, human-first design skill suite, offline design-intelligence registry, and zero-dependency anti-AI-slop auditor (Python 3.10+ stdlib only).

## Core Skill Entrypoints

- Universal design philosophy: `skills/enamel/SKILL.md`
- Unconstrained web craft lens: `skills/enamel-web/SKILL.md`
- De-slop, critique & Visual QA hardening lens: `skills/enamel-polish/SKILL.md`
- Mute-button copy & pre-AI naming lens: `skills/enamel-copy/SKILL.md`
- Optional native mobile lens (Compose/SwiftUI/Flutter/RN): `skills/enamel-native/SKILL.md`

## Standard Workflow for Any UI Task

1. **Check or create persistent project memory (`ENAMEL.md`):**
   ```bash
   python3 skills/enamel/scripts/brief.py "<plain request>" --write ./ENAMEL.md
   python3 skills/enamel/scripts/brief.py --check ./ENAMEL.md
   ```
2. **Build by hand** following `ENAMEL.md`, unconstrained space (`references/space.md`), 60/25/12/3 mineral light (`references/color.md`), physical-imprint typography (`references/typography.md`), material motion (`references/motion.md`), and mute-button copy (`references/copy.md`).
3. **Export tokens or harness rules to a target project when requested:**
   ```bash
   python3 skills/enamel/adapters/compile_tokens.py --from-brief ./ENAMEL.md --out <target-project>/theme
   python3 skills/enamel/adapters/export_harness.py --targets cursor copilot windsurf cline codex claude-hook --out <target-project>
   ```
4. **Verify before finishing (zero external dependencies):**
   ```bash
   python3 -m unittest discover -s tests -v
   python3 skills/enamel/scripts/audit.py --check-palettes
   python3 skills/enamel/scripts/audit.py docs/ --mode web --strict
   python3 skills/enamel/scripts/audit.py skills/enamel/adapters/examples/ --mode native --strict
   ```

## Hard Prohibitions

- Zero external Python packages in `skills/enamel/scripts/`, `skills/enamel/adapters/`, or `tests/`.
- Zero synthetic AI neon gradients, gradient headline text, laser glow shadows, `transition: all`, `scale(0)` reveals, bare `Inter`/`Roboto` display fonts, decorative `// EYEBROW` labels, or `[Vibe]+[Tech]` compound names.
- Never repeat one stacked-band layout skeleton across unrelated projects.
