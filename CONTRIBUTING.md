# Contributing to Enamel

Enamel is built around four simple standards: **human-first daylight pigment**, **unconstrained spatial craft**, **silent-by-default copy**, and **zero-dependency verification**.

## Ways to Contribute

- **New Starter Pigment Studies** (`skills/enamel/data/palettes.json`) — Real mineral or daylight color worlds that pass WCAG 2.1 AA (≥ 4.5:1 text contrast) and natural OKLCH chroma bounds.
- **New Showcase Worlds** (`docs/worlds/<name>.html`) — Standalone live demonstrations with a distinct spatial architecture, floating navigation paradigm, and lightweight vanilla-JS interaction.
- **Optional Platform Adapters** (`skills/enamel/adapters/`) — Clean framework bridges that stay completely out of the core skill.
- **Auditor Rules & Precision Improvements** (`skills/enamel/scripts/audit.py`) — High-signal, low-false-positive anti-slop rules using Python's standard library only.

## Required Verification Before Opening a PR

Run the same script CI runs, from the repository root:

```bash
bash scripts/verify.sh
```

To check a specific interpreter (CI runs Python 3.10, 3.11, 3.12 and 3.13):

```bash
PYTHON=python3.10 bash scripts/verify.sh
```

Every check must pass with zero external Python packages. Add new verification steps to `scripts/verify.sh`, not to the workflow file, so local runs and CI never drift apart.

## Pull Request Flow

- `main` is protected: changes land only through pull requests, and the `verify` check (all Python versions) must pass.
- Open an issue first for anything beyond a small fix, using one of the issue forms.
- Fill in the PR template checklist and link the issue with `Fixes #<n>`.
- Open issues with a testable outcome have an acceptance test in `tests/test_issues.py` marked `@open_issue(<n>)`. A fix PR removes that marker; CI fails if a marked test starts passing, so the marker can't be forgotten. See why each one fails today with `ENAMEL_RUN_OPEN_ISSUES=1 python3 -m unittest tests.test_issues -v`.

## Craft Guidelines

1. **Name things like a human.** Single pre-AI real-world nouns (`Astrolabe`, `Silt`, `Canopy`, `Rust`, `Fathom`, `Cirrus`)—never `[Vibe]+[Tech]` compounds.
2. **Start silent.** Remove subtitles, decorative `// EYEBROW` labels, and hype badges unless a real user would genuinely stall without them.
3. **Avoid synthetic neon slop.** Prefer mineral, ceramic, botanical, or dusk daylight pigments over high-chroma purple/cyan laser gradients.
4. **Never lock into one layout.** Let each world's 5-line Design Brief dictate its space and navigation.
