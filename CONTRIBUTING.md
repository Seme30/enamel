# Contributing to Enamel

Enamel is built around four simple standards: **human-first daylight pigment**, **unconstrained spatial craft**, **silent-by-default copy**, and **zero-dependency verification**.

## Ways to Contribute

- **New Starter Pigment Studies** (`skills/enamel/data/palettes.json`) — Real mineral or daylight color worlds that pass WCAG 2.1 AA (≥ 4.5:1 text contrast) and natural OKLCH chroma bounds.
- **New Showcase Worlds** (`docs/worlds/<name>.html`) — Standalone live demonstrations with a distinct spatial architecture, floating navigation paradigm, and lightweight vanilla-JS interaction.
- **Optional Platform Adapters** (`skills/enamel/adapters/`) — Clean framework bridges that stay completely out of the core skill.
- **Auditor Rules & Precision Improvements** (`skills/enamel/scripts/audit.py`) — High-signal, low-false-positive anti-slop rules using Python's standard library only.

## Required Verification Before Opening a PR

Run the full Enamel verification suite from the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 skills/enamel/scripts/audit.py --check-palettes
python3 skills/enamel/scripts/audit.py docs/index.html --mode web --strict
python3 skills/enamel/scripts/audit.py docs/worlds/ --mode web --strict
python3 skills/enamel/scripts/audit.py docs/benchmark/after.html --baseline docs/benchmark/before-audit.json --mode web --strict
python3 skills/enamel/scripts/audit.py skills/enamel/adapters/examples/ --mode native --strict
python3 skills/enamel/adapters/compile_tokens.py --palette sunlit --targets css design-md compose swiftui flutter rn --out /tmp/enamel_ci_check
python3 skills/enamel/adapters/export_harness.py --targets all --out /tmp/enamel_ci_harness
python3 skills/enamel/scripts/audit.py /tmp/enamel_ci_check --strict
rm -rf /tmp/enamel_ci_check /tmp/enamel_ci_harness
```

Every check must report **0 findings** with zero external Python packages required.

## Craft Guidelines

1. **Name things like a human.** Single pre-AI real-world nouns (`Astrolabe`, `Silt`, `Canopy`, `Rust`, `Fathom`, `Cirrus`)—never `[Vibe]+[Tech]` compounds.
2. **Start silent.** Remove subtitles, decorative `// EYEBROW` labels, and hype badges unless a real user would genuinely stall without them.
3. **Avoid synthetic neon slop.** Prefer mineral, ceramic, botanical, or dusk daylight pigments over high-chroma purple/cyan laser gradients.
4. **Never lock into one layout.** Let each world's 5-line Design Brief dictate its space and navigation.
