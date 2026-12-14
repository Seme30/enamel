# Changelog

All notable changes to **Enamel** are documented here.

## [2.4.0] — Phase 4 Detectors, Open Briefs & Anti-House-Style Fixes

### Added
- **Phase 4 slop detectors** in `audit.py` (hard-offset shadows, stripe gradients, side-tab borders, pulsing dots, extreme tracking, justified text, aphoristic cadence, bounce easing, all-caps body, eyebrow chips, placeholder images, skipped headings, em-dash overuse, unpaused marquees), `ENAMEL.md` drift checks via `--brief`, `--scope`, and stdin audits. Specimens for every rule in `docs/slop.html`.
- **Open briefs (#2):** prompts no preset fits get an `ENAMEL.md` with `TODO` slots instead of a silent Sunlit fallback; `--check` fails until they are filled.
- **Placard and Baize palettes (#3):** the first colored grounds (signage yellow, green felt) and new anchor hues. 14 palettes.
- **New audit rules:** `unlabeled-control` (#10), `overused-display-font` (#4), `label-above-heading` and `tailwind-default-color` (#8).
- **Editorial Sections architecture (#7)** for law, health, finance, government, docs and commerce.
- **Contribution pipeline:** `scripts/verify.sh`, Python 3.10–3.13 CI matrix, protected `main`, issue/PR templates, CODEOWNERS, and acceptance tests per issue in `tests/test_issues.py`.

### Changed
- **Typography (#4):** six pairings move off AI-default faces (Fraunces, Plus Jakarta Sans, Instrument Serif, Syne, Space Grotesk, Playfair Display).
- **Copy (#5):** reference examples are plain subject copy instead of fragment slogans; "Italic Breath" removed.
- **Vocabulary (#6):** ceramic terms no longer leak into non-ceramic briefs (Amber uses linen motion; Dusk/Silt `clay` pigments renamed).
- **Layouts (#7):** interactive architectures are used only for exploratory subjects.
- **Navigation (#10):** `floating-pebbles` keeps link labels on mobile.
- **Craft Score (#8):** documented as a floor, not a quality grade; brief contracts no longer auto-allow `#000000`.
- **Showcase:** homepage uses Sunlit's own anchor and the new porcelain-editorial faces; world labels sit below their headings; `slop.html` is linked from the homepage and README.

## [2.3.0] — Universal Harness Distribution, Full `agentskills.io` Spec & Lean Packaging

### Added
- **Full `agentskills.io` Frontmatter Compliance** across all 5 skills (`license`, `compatibility`, `metadata.author`, `metadata.version`, `metadata.repository`, `metadata.category`, plus explicit `Do not use for...` negative boundaries).
- **Root `AGENTS.md`** for OpenAI Codex, Amp, Goose, and universal repository agent discovery.
- **Multi-Harness Exporter (`skills/enamel/adapters/export_harness.py`)** generating native rules for Cursor (`.cursor/rules/enamel.mdc`), GitHub Copilot (`.github/copilot-instructions.md`), Windsurf (`.windsurfrules`), Cline (`.clinerules`), Codex (`AGENTS.md`), and a non-blocking **Claude Code `PostToolUse` auto-audit hook** (`.claude/hooks/enamel_audit_hook.py` + safe `.claude/settings.json` merging), optionally synced with `--from-brief ./ENAMEL.md`.
- **Harness & README Integrity Unit Tests** in `tests/test_enamel.py` verifying all 6 harness outputs, hook execution on UI vs. non-UI files, and README screenshot paths.

### Changed
- Optimized `docs/assets/` (`6.9M -> 3.5M`) and converted `docs/screenshots/` to crisp `1440px` JPEGs (`4.2M -> 1.1M`), cutting showcase media weight by 58% for faster `npx skills add` installs.

## [2.2.0] — Craft Depth, Offline Design Intelligence, De-Slop Steering & Automated Verification

### Added
- **Typography & Material Motion References** (`skills/enamel/references/typography.md`, `skills/enamel/references/motion.md`) covering optical scale math, variable axes (`SOFT`/`WONK`/`GRAD`), metric-matched CLS fallbacks, dark-mode optical compensation, non-Latin script safety, material motion curves, Hooke's-law spring drag physics, and accessibility parity.
- **Offline Design-Intelligence Registries** (`skills/enamel/data/`): expanded `palettes.json` to **12 WCAG 2.1 AA + OKLCH verified palettes** + declarative `material_optics`, added `typography.json` (**10 curated non-slop pairings**), and `navigations.json` (**8 floating/non-topbar navigation paradigms** including `quiet-rail`).
- **Creative Brief & Persistent Memory CLI** (`skills/enamel/scripts/brief.py`) with confidence scoring, runners-up, honest `bespoke` mixing guidance, `--write ./ENAMEL.md`, and `--check ./ENAMEL.md`.
- **De-Slop, Steering & Visual Hardening** (`skills/enamel/references/polish.md` + `skills/enamel-polish/SKILL.md`): 5-Dimension Critique Card (with Physical World Coherence check), 7 surgical steering verbs (`deslop`, `unbind`, `sculpt`, `relight`, `distill`, `quiet`, `harden`), and bounded 2-pass Visual QA Gate.
- **Unit Test Suite & Trigger Evals** (`tests/test_enamel.py` + `evals/trigger-evals.json` with 30 positive and 22 negative evals including near-miss UI-adjacent negatives), wired directly into GitHub Actions CI.

### Changed
- Upgraded `skills/enamel/scripts/audit.py` with motion (`transition: all`, `scale(0)`/`scale: 0`, `missing-reduced-motion` across CSS/HTML/JSX/TSX), typography (`slop-display-font`), accessibility (locally scoped `outline-none-unsafe`), CSS Color 4 & Tailwind v4 detection, `harsh-void-black`, `enamel-ignore-next-line`, file-normalized **0–100 Craft Score**, `--baseline` delta comparisons, and full `dark.*` OKLCH + `anchor` WCAG verification in `--check-palettes`.
- Upgraded `skills/enamel/adapters/compile_tokens.py` to support `--from-brief ./ENAMEL.md`, emit unified color + typography + motion/optics CSS tokens, and fix `color-scheme` and dark-native Compose/Flutter schemes.

## [2.0.0] — Unconstrained Spatial Craft & Six-World Showcase

### Added
- **Unconstrained Spatial System** (`skills/enamel/references/space.md`) introducing 6 non-grid spatial architectures (*Sunlit Atelier Table*, *Z-Plane Editorial Collage*, *Pinned Spatial Journey*, *Orbital Field*, *Specimen Wall*, *Diagonal Ribbon*).
- **Six Standalone Live Showcase Worlds** (`docs/worlds/`), each with bespoke 3D/editorial art, interactive vanilla-JS mechanics, and a distinct floating navigation paradigm:
  - **Astrolabe** (`galactic.html`) — Deep observatory with bottom-right rotating brass orbital compass + planetary orrery.
  - **Silt** (`desert.html`) — Alkali desert with left vertical milepost margin spine + sun azimuth scrubber.
  - **Canopy** (`greenery.html`) — Living terraced greenery civilization with bottom-center botanical glass dock + elevation explorer.
  - **Rust** (`wasteland.html`) — Red Basin Corten wind-citadel with top-left cantilevered Corten wind-louvers + live dust-mote anemometer.
  - **Fathom** (`fathom.html`) — Hadal ocean bathysphere with right-edge hydrostatic wire-depth scrubber + click-to-ping brass sonar.
  - **Cirrus** (`cirrus.html`) — High-altitude cloud monastery with top-center suspended catenary wind-pennant tether + ridge-wind stream control.
- **Interactive Sunlit Atelier Table** on `docs/index.html` with draggable glazed ceramic principle stones, tactile `⋮⋮ drag` indicators, animated drag beacon, `Scatter`/`Tidy` controls, live palette pebbles, upgraded 3D porcelain tooth navbar logo, and Design Brief Interpreter.
- **Optional Platform Adapters** (`skills/enamel/adapters/` and `skills/enamel-native/`) isolating CSS/Compose/SwiftUI/Flutter/React Native tooling cleanly from the pure design core.
- **GitHub Actions Audit CI** (`.github/workflows/enamel-audit.yml`) verifying palettes, showcase pages, native examples, and token compilation on every push and PR.

### Changed
- Upgraded `skills/enamel/data/palettes.json` to v2 schema with 5 WCAG-verified starter pigment studies (`sunlit`, `kiln`, `garden`, `coast`, `dusk`).
- Precision-tuned `skills/enamel/scripts/audit.py` with lightness- and chroma-aware OKLCH electric neon detection, alpha-aware glow checks, native-only rule gating, and `enamel-ignore` support.
- Updated `.claude-plugin/` manifests to `2.0.0`.
