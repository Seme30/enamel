<div align="center">

# Enamel

**An unconstrained, human-first design skill, Design Brief Interpreter, and zero-dependency anti-AI-slop auditor.**

Named after **enamel** — the translucent, sunlit outer armor of a human tooth and the vitreous glaze fired onto ceramic. Joyful daylight pigment on the surface; durable, honest craft underneath.

[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero%20(Python%20stdlib)-1d4ed8?style=flat-square)](#cli-tools-pure-python-zero-dependencies)
[![WCAG 2.2 AA/AAA](https://img.shields.io/badge/contrast-WCAG%202.2%20AA%2FAAA-1f6f50?style=flat-square)](#verified-audit--test-results)
[![OKLCH Audited](https://img.shields.io/badge/color-OKLCH%20mineral%20pigment-c4532d?style=flat-square)](#cli-tools-pure-python-zero-dependencies)
[![License: MIT](https://img.shields.io/badge/license-MIT-171512?style=flat-square)](LICENSE)

<br />

<img src="docs/screenshots/enamel-hero.jpg" alt="Enamel Showcase — Z-Plane Editorial Opening with 3D porcelain tooth navbar logo, sunlit studio photography, and live glazed palette pebbles" width="100%" />

</div>

---

## Install

```bash
# Full suite (skills.sh / Cursor / Codex / Antigravity / Gemini CLI)
npx skills add Seme30/enamel

# Or install the core skill paired with a focused lens
npx skills add Seme30/enamel --skill enamel --skill enamel-web
npx skills add Seme30/enamel --skill enamel --skill enamel-polish
npx skills add Seme30/enamel --skill enamel --skill enamel-copy
npx skills add Seme30/enamel --skill enamel --skill enamel-native
```

Also ships [`.claude-plugin/`](.claude-plugin/plugin.json) manifests for Claude Code marketplaces.

---

## Interactive Studio Table

Enamel rejects rigid 12-column SaaS grids and cookie-cutter stacked bands. The main showcase ([`docs/index.html`](docs/index.html)) opens with a Z-plane editorial collage and flows into an interactive **Sunlit Atelier Table** where glazed ceramic principle stones, studio photography, and a live **Design Brief Interpreter** can be grabbed, dragged, scattered, tidied, and relit across 5 mineral daylight palettes (`Sunlit`, `Kiln`, `Garden`, `Coast`, `Dusk`).

<img src="docs/screenshots/enamel-studio-table.jpg" alt="Enamel Studio Table — draggable glazed ceramic stones with tactile drag indicators and interactive Design Brief Interpreter" width="100%" />

---

## Six Worlds, One Philosophy

To prove Enamel is a **universal craft discipline** rather than a single recycled template, [`docs/worlds/`](docs/worlds/) ships six standalone interactive websites across radically different sectors, light conditions, typography, and **floating navigation paradigms**—every single one passing `audit.py --mode web --strict` with **0 findings**.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/worlds/galactic.html">
        <img src="docs/screenshots/world-astrolabe.jpg" alt="Astrolabe — Galactic Observatory showcase with bottom-right brass orbital compass" width="100%" />
      </a>
      <br />
      <strong>Astrolabe</strong> — <em>Galactic Observatory</em><br />
      <code>Orbital Field</code> · <strong>Floating bottom-right brass orbital compass</strong><br />
      Mineral night indigo, hammered brass, and alabaster vellum (zero purple-cyan neon) with an interactive planetary orrery that rotates the live compass azimuth.
    </td>
    <td width="50%" valign="top">
      <a href="docs/worlds/desert.html">
        <img src="docs/screenshots/world-silt.jpg" alt="Silt — Soulless Alkali Desert showcase with left vertical milepost margin spine" width="100%" />
      </a>
      <br />
      <strong>Silt</strong> — <em>Alkali Desert Silence</em><br />
      <code>Diagonal Horizon &amp; Ma</code> · <strong>Left vertical milepost margin spine</strong><br />
      Extreme negative space, bleached alkali chalk, zero top header, and a live sun-azimuth switcher (<em>Cold Dawn</em> / <em>Salt Noon</em> / <em>Red Dusk</em>).
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/worlds/greenery.html">
        <img src="docs/screenshots/world-canopy.jpg" alt="Canopy — Living Greenery Civilization showcase with bottom-center botanical glass dock" width="100%" />
      </a>
      <br />
      <strong>Canopy</strong> — <em>Living Greenery Civilization</em><br />
      <code>Z-Plane Terraced Collage</code> · <strong>Bottom-center botanical glass dock</strong><br />
      Sunlit limestone arches, cedar footbridges, misty cascades, and an interactive terraced elevation explorer (<code>180m</code> down to <code>0m</code> seed vaults).
    </td>
    <td width="50%" valign="top">
      <a href="docs/worlds/wasteland.html">
        <img src="docs/screenshots/world-rust.jpg" alt="Rust — Red Basin Wind-Citadel showcase with top-left cantilevered Corten steel louvers" width="100%" />
      </a>
      <br />
      <strong>Rust</strong> — <em>Red Basin Wind-Citadel</em><br />
      <code>Atmospheric Z-Stage</code> · <strong>Top-left cantilevered Corten louvers</strong><br />
      Colossal curved weathering-steel wind monoliths, raw-linen condensation sails, a draggable wind-bearing dial, and a live HTML5 canvas mineral dust stream.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/worlds/fathom.html">
        <img src="docs/screenshots/world-fathom.jpg" alt="Fathom — Hadal Ocean Bathysphere showcase with right-edge hydrostatic wire-depth scrubber" width="100%" />
      </a>
      <br />
      <strong>Fathom</strong> — <em>−6,400m Hadal Bathysphere</em><br />
      <code>Depth Camera Porthole</code> · <strong>Right-edge hydrostatic wire-depth scrubber</strong><br />
      Riveted bronze bathysphere porthole aperture, live <code>ATM</code> pressure readout, and a click-to-ping brass bathymetric sonar canvas.
    </td>
    <td width="50%" valign="top">
      <a href="docs/worlds/cirrus.html">
        <img src="docs/screenshots/world-cirrus.jpg" alt="Cirrus — High-Altitude Wind Monastery showcase with top-center suspended catenary wind-pennant tether" width="100%" />
      </a>
      <br />
      <strong>Cirrus</strong> — <em>+4,820m Cloud Monastery</em><br />
      <code>Cloud-Deck Z-Planes</code> · <strong>Top-center suspended catenary wind pennants</strong><br />
      Limewash alpine pavilions above morning clouds with a live ridge-wind slider that bends the SVG hemp tether, sways the pennants, and parts translucent mist veils.
    </td>
  </tr>
</table>

---

## Independent Subagent Redesign Benchmark (Before vs. After)

To verify that Enamel works cold for an independent coding agent—not just hand-authored demos—we gave a **fresh subagent with zero conversation context** a realistic dark-neon AI-slop SaaS page ([`docs/benchmark/before.html`](docs/benchmark/before.html)) and instructed it to follow only `SKILL.md`, `enamel-polish`, and `brief.py` to produce [`docs/benchmark/after.html`](docs/benchmark/after.html) while preserving all 3 interactive controls (`Summit / Pass / Valley` station switcher, `°C / °F` live unit toggle, and alert registration form).

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/benchmark/before.html">
        <img src="docs/screenshots/benchmark-before.jpg" alt="Before — Vanilla-LLM dark neon AI-slop baseline scoring 0/100" width="100%" />
      </a>
      <br />
      <strong>Before (Vanilla LLM Baseline)</strong> — Craft Score <strong>0/100 (AI Slop)</strong><br />
      97 findings (36 errors, 61 warnings), purple-cyan gradient text, laser glows, <code>Inter</code>, <code>// EYEBROW</code> tags, 10 Tailwind utility walls, 332 words of hype copy.
    </td>
    <td width="50%" valign="top">
      <a href="docs/benchmark/after.html">
        <img src="docs/screenshots/benchmark-after.jpg" alt="After — Independent subagent Enamel redesign scoring 100/100" width="100%" />
      </a>
      <br />
      <strong>After (Blind Enamel Subagent Redesign)</strong> — Craft Score <strong>100/100 (Museum Craft)</strong><br />
      0 findings, persistent <a href="docs/benchmark/ENAMEL.md"><code>ENAMEL.md</code></a> (<code>cirrus</code> + <code>alpine-pennant</code> + catenary wind pennants), 135 crisp words, 3/3 controls verified live.
    </td>
  </tr>
</table>

| Metric (Reproducible in [`docs/benchmark/metrics.json`](docs/benchmark/metrics.json)) | Before | After | Delta |
| --- | ---: | ---: | ---: |
| **Enamel Craft Score (`audit.py --baseline`)** | `0 / 100` *(AI Slop)* | **`100 / 100`** *(Museum Craft)* | **`+100 pts`** |
| **Audit Findings (Errors / Warnings)** | `36` errors · `61` warnings | **`0` errors · `0` warnings** | **`-97 findings`** |
| **Distinct Slop Rule Categories Eliminated** | `14` active rule violations | **`0`** | **`14 / 14 fixed`** |
| **Visible Copy Word Count** | `332` words | **`135` words** | **`-59.3%`** |
| **Tailwind Utility-Wall Elements (`>= 10` classes)** | `10` | **`0`** | **`-100%`** |
| **Interactive Controls Preserved & Browser-Verified** | `3 / 3` | **`3 / 3`** | **0 regressions** |
| **Accessibility & Motion (`:focus-visible` / `reduced-motion` / hover-gating)** | `0 / 3` | **`3 / 3`** | **Full parity** |
| **Mobile (`390×844`) & Desktop (`1440×900`) Horizontal Overflow** | — | **`0 px`** | **Clean** |

---

## Real-World Multi-Page Site Migration (`smart-email-nexus.lovable.app` → `Vellum`)

Real migrations cannot stop at a single landing page. We inspected a real live Lovable-built AI-slop SaaS site (`https://smart-email-nexus.lovable.app/`), inventoried every header item, CTA, modal, form, and footer column, and passed the **entire site** through Enamel's **Multi-Page Migration & Shell Parity** workflow (`brief.py --routes` → `shell.css`/`shell.js` → 5 full routes → `audit.py --strict` → live browser QA).

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/studies/smart-email-nexus/original-live.jpg">
        <img src="docs/studies/smart-email-nexus/original-live.jpg" alt="Live AI-slop original — Smart Email Nexus with #8B5CF6 purple orbs and broken wrapping Try It nav" width="100%" />
      </a>
      <br />
      <strong>Before — Live <code>smart-email-nexus.lovable.app</code></strong><br />
      <code>#0F172A</code> void + <code>#8B5CF6</code> purple glow orbs, broken 2-line <code>Try / It</code> nav pill, empty <code>1,550 px</code> <code>#timeline</code> gap, fake <code>Sarah Chen, CEO, TechFlow</code> quote, no-op trial/pricing buttons, Rickroll demo modal, dead <code>#about</code>/<code>#contact</code> links, and <code>/privacy</code> + <code>/terms</code> 404s.
    </td>
    <td width="50%" valign="top">
      <a href="docs/studies/smart-email-nexus/redesign.html">
        <img src="docs/studies/smart-email-nexus/redesign-live.jpg" alt="After — 5-page Enamel Vellum migration scoring 100/100 across 7 files" width="100%" />
      </a>
      <br />
      <strong>After — 5-Page <code>Vellum</code> Migration (<a href="docs/studies/smart-email-nexus/redesign.html"><code>redesign.html</code></a>)</strong><br />
      <strong>Craft Score 100/100 (Museum Craft)</strong> across all 7 files (<code>kiln</code> + <code>hearth-press</code> + <code>margin-spine</code>), live Drafting Sheet above the fold, working <code>&lt;dialog&gt;</code> trial &amp; walkthrough modals, full Contact Sales form, 4-column editorial footer, and <code>5/5</code> verified routes.
    </td>
  </tr>
</table>

| Live Migration Metric ([`docs/studies/smart-email-nexus/`](docs/studies/smart-email-nexus/ENAMEL.md)) | Live Original | Enamel Migration (`Vellum`) | Outcome |
| --- | ---: | ---: | --- |
| **Working Routes Verified (HTTP 200)** | `1` *(2 × 404s + 2 dead anchors)* | **`5 / 5`** (`redesign`, `about`, `contact`, `privacy`, `terms`) | **0 broken links · 0 dead anchors** |
| **Broken Interactive Controls / Dead Flows** | `5` *(no-op CTAs, failing API toast, Rickroll modal, 3 no-op icons)* | **`0`** *(live Drafting Sheet, `<dialog>` trial/walkthrough, Contact form, billing toggle)* | **100% working live** |
| **Empty Broken Layout Voids** | `1,550 px` empty `#timeline` | **`0 px`** | **Eliminated** |
| **Enamel Strict Audit (`audit.py --strict`)** | Multiple palette, copy & link defects | **`100 / 100`** *(7 files · 0 errors · 0 warnings)* | **Museum Craft** |
| **Desktop (`1440×900`) & Mobile (`390×844`) QA** | Wrapping `"Try / It"` nav pill | **`0 px` overflow · `0` console errors** | **Verified across all 5 pages** |

---

## Core Design Principles

1. **Interpret User Intent & Persist Memory (`ENAMEL.md`)** ([`interpret.md`](skills/enamel/references/interpret.md) · [`brief.py`](skills/enamel/scripts/brief.py)) — Translate any plain request into a verified 5-line Creative Brief (`Posture`, `Physical Metaphor`, `Spatial Architecture`, `Light & Pigment`, `Copy Cut`) and save it as persistent `ENAMEL.md` project memory so future sessions never drift.
2. **Unconstrained Spatial Craft & Floating Navs** ([`space.md`](skills/enamel/references/space.md) · [`navigations.json`](skills/enamel/data/navigations.json)) — Choose from **8 spatial topologies** and a plain top bar plus **8 floating navigation paradigms** for exploratory subjects with genuine negative space (*ma*) and clean mobile degradation below `860px`.
3. **Mineral Daylight Pigment, Type & Material Motion** ([`color.md`](skills/enamel/references/color.md) · [`typography.md`](skills/enamel/references/typography.md) · [`motion.md`](skills/enamel/references/motion.md)) — **18 WCAG 2.2 AA + OKLCH verified palettes** ([`palettes.json`](skills/enamel/data/palettes.json)), **12 curated non-slop font pairings** ([`typography.json`](skills/enamel/data/typography.json)), and weighted physical material motion with zero `transition: all` or `scale(0)` slop.
4. **Surgical De-Slop, Critique & Visual Hardening** ([`polish.md`](skills/enamel/references/polish.md) · [`enamel-polish`](skills/enamel-polish/SKILL.md)) — 7 steering verbs (`deslop`, `unbind`, `sculpt`, `relight`, `distill`, `quiet`, `harden`), a 5-dimension Critique Card, and a bounded 2-pass desktop/mobile Visual QA Gate.
5. **Start Silent, Earn Every Word** ([`copy.md`](skills/enamel/references/copy.md)) — Cut decorative `// EYEBROW` tags, hype buzzwords, and subtitle bloat; name products with single grounded pre-AI nouns.
6. **Core Pure, Platform Adapters Optional** — Optional handwritten CSS and native mobile adapters (`Compose`, `SwiftUI`, `Flutter`, `React Native`) live cleanly under [`skills/enamel/adapters/`](skills/enamel/adapters/) and [`skills/enamel-native/`](skills/enamel-native/SKILL.md).

---

## CLI Tools (Pure Python, Zero Dependencies)

### 1. Creative Brief & Persistent `ENAMEL.md` Engine

```bash
# List all 18 palettes, 12 typography pairings, and 9 navigations
python3 skills/enamel/scripts/brief.py --list

# Generate a verified 5-Line Creative Brief and save ENAMEL.md project memory
python3 skills/enamel/scripts/brief.py "Himalayan alpine cloud tea house" --write ./ENAMEL.md

# Lock a multi-page site migration map into ENAMEL.md (and verify every route exists on disk)
python3 skills/enamel/scripts/brief.py "calm editorial correspondence desk" \
  --source-url "https://example.com" \
  --routes "Desk:index.html, About:about.html, Contact:contact.html, Privacy:privacy.html, Terms:terms.html" \
  --write ./ENAMEL.md

# Validate an existing ENAMEL.md against registries and declared route files
python3 skills/enamel/scripts/brief.py --check ./ENAMEL.md
```

### 2. Anti-Slop Auditor & Craft Score Engine

The Craft Score is a floor, not a grade: 100 means no *known* anti-pattern was found, not that the design is good.
Every rule has a live before/after specimen in [`docs/slop.html`](docs/slop.html).

```bash
# Audit all 18 starter palettes (light + dark WCAG 2.2 AA + OKLCH)
python3 skills/enamel/scripts/audit.py --check-palettes

# Audit web files (outputs 0-100 Craft Score + actionable fix hints)
python3 skills/enamel/scripts/audit.py docs/ --mode web --strict

# Track before/after Craft Score delta during refactoring
python3 skills/enamel/scripts/audit.py ./src --json > before.json
python3 skills/enamel/scripts/audit.py ./src --baseline before.json --strict

# Audit native mobile code or emit GitHub SARIF
python3 skills/enamel/scripts/audit.py skills/enamel/adapters/examples/ --mode native --strict
python3 skills/enamel/scripts/audit.py ./src --sarif
```

Precision checks include lightness- and chroma-aware OKLCH electric neon detection, WCAG 2.2 contrast verification, CSS/Tailwind v3 & v4 neon gradients, CSS Color 4 & rgba glow shadows, `transition: all`, `scale(0)`/`scale: 0` reveals, `missing-reduced-motion`, bare `Inter`/`Roboto`/`Poppins` display fonts, locally scoped `outline: none`, pure `#000000` void canvases, decorative `// EYEBROW` labels, AI buzzwords / `[Vibe]+[Tech]` compound names, cross-page HTML link & anchor integrity (`broken-local-link`, `dead-hash-anchor`), and native mobile checks. Inline (`enamel-ignore`) and next-line (`enamel-ignore-next-line`) suppressions are supported.

### 3. Optional Unified Multi-Platform Token Compiler

```bash
# Compile directly from persistent ENAMEL.md (unified color + type + motion CSS + DESIGN.md)
python3 skills/enamel/adapters/compile_tokens.py --from-brief ./ENAMEL.md --out ./theme

# Or specify palette + explicit multi-platform targets
python3 skills/enamel/adapters/compile_tokens.py \
  --palette kiln \
  --targets css design-md compose swiftui flutter rn \
  --out ./theme
```

### 4. Multi-Harness Exporter & Claude Code Auto-Audit Hook

Distribute Enamel (and optionally your project's `ENAMEL.md`) to **Cursor**, **GitHub Copilot**, **Windsurf**, **Cline**, **OpenAI Codex (`AGENTS.md`)**, and **Claude Code** (`PostToolUse` auto-audit hook):

```bash
# Export to Cursor (.cursor/rules/enamel.mdc) + Copilot (.github/copilot-instructions.md)
python3 skills/enamel/adapters/export_harness.py --targets cursor copilot --out .

# Export to all harnesses + install non-blocking Claude Code PostToolUse hook synced with ENAMEL.md
python3 skills/enamel/adapters/export_harness.py --targets all --from-brief ./ENAMEL.md --out .
```

---

## Verified Audit & Test Results

All checks run automatically in [`.github/workflows/enamel-audit.yml`](.github/workflows/enamel-audit.yml) using Python 3.12 with zero external packages:

| Verification Check | Command | Result |
| --- | --- | --- |
| Unit Tests, Regression & Trigger Eval Sanity | `python3 -m unittest discover -s tests -v` | **22/22 passing** |
| 18 Starter Palettes (Light + Dark WCAG 2.2 AA + OKLCH) | `python3 skills/enamel/scripts/audit.py --check-palettes` | **0 findings · 100/100** |
| Main Showcase + All 6 Live Worlds + Benchmark `after.html` | `audit.py docs/index.html`, `docs/worlds/`, `docs/benchmark/after.html --strict` | **0 findings · 100/100** |
| Real-World 5-Page Migration (`docs/studies/smart-email-nexus/`) | `brief.py --check` + `audit.py docs/studies/smart-email-nexus/ --mode web --strict` | **7/7 files · 5/5 routes · 100/100** |
| Optional Native Examples (Compose & SwiftUI) | `python3 skills/enamel/scripts/audit.py skills/enamel/adapters/examples/ --mode native --strict` | **0 findings · 100/100** |
| Brief Engine & Multi-Platform Compiler (18 palettes × 6 targets) | `brief.py --write/--check` + `compile_tokens.py` + `audit.py --strict` | **0 findings · 100/100** |
| Visual Browser QA (`1440×900` desktop + `390×844` mobile) | Live render of `index.html`, `#atelier`, all 6 worlds, `benchmark/after.html`, and all 5 Vellum routes | **0 broken links · 0px overflow** |

---

## Local Preview & GitHub Pages

Preview the interactive showcase and all 6 worlds locally:

```bash
python3 -m http.server 8765 --directory docs
# Open http://127.0.0.1:8765/index.html
```

To host publicly on GitHub Pages, enable **Settings → Pages → Deploy from a branch → `main` / `/docs`**.

---

## Repository Structure

```text
enamel/
├── AGENTS.md                                # Universal Codex / Amp / Goose instructions
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── .github/
│   └── workflows/
│       └── enamel-audit.yml                 # Automated WCAG, OKLCH & compiler CI
├── docs/
│   ├── index.html                           # Unconstrained studio showcase & Atelier Table
│   ├── worlds/                              # 6 distinct live showcase worlds
│   │   ├── galactic.html                    # Astrolabe (orbital compass)
│   │   ├── desert.html                      # Silt (left margin spine)
│   │   ├── greenery.html                    # Canopy (bottom glass dock)
│   │   ├── wasteland.html                   # Rust (cantilevered Corten louvers)
│   │   ├── fathom.html                      # Fathom (right hydrostatic wire)
│   │   └── cirrus.html                      # Cirrus (catenary wind pennants)
│   ├── benchmark/                           # Reproducible blind subagent redesign benchmark
│   │   ├── before.html                      # Vanilla-LLM AI-slop baseline (0/100)
│   │   ├── after.html                       # Blind Enamel subagent redesign (100/100)
│   │   ├── ENAMEL.md                        # Generated persistent project brief
│   │   └── metrics.json                     # Verified before/after empirical metrics
│   ├── studies/
│   │   └── smart-email-nexus/               # Real-world 5-page live site migration (Vellum)
│   │       ├── ENAMEL.md                    # Brief + 5-route site map contract
│   │       ├── shell.css / shell.js         # Shared margin spine, 4-col footer & <dialog> flows
│   │       ├── redesign.html                # Desk + Drafting Sheet + Rhythm + Trust + Rates
│   │       ├── about.html / contact.html    # Repaired #about, #security & Contact Sales form
│   │       ├── privacy.html / terms.html    # Repaired /privacy and /terms 404 routes
│   │       └── original-live.jpg / redesign-live.jpg
│   ├── assets/                              # Sunlit porcelain, human & world studio imagery
│   └── screenshots/                         # Verified 1440x900 visual QA & benchmark captures
├── skills/
│   ├── enamel/
│   │   ├── SKILL.md                         # Universal core design skill
│   │   ├── data/
│   │   │   ├── palettes.json                # 18 WCAG + OKLCH palettes + material optics
│   │   │   ├── typography.json              # 12 curated non-slop font pairings
│   │   │   └── navigations.json             # plain top bar + 8 floating nav paradigms
│   │   ├── references/
│   │   │   ├── interpret.md                 # Plain request -> 5-line Creative Brief
│   │   │   ├── space.md                     # 7 unconstrained spatial architectures
│   │   │   ├── color.md                     # 60/25/12/3 pigment + porcelain glaze optics
│   │   │   ├── typography.md                # Physical-imprint type & optical sizing
│   │   │   ├── motion.md                    # Material motion, Hooke's-law springs & a11y
│   │   │   ├── polish.md                    # 7 steering verbs, Critique Card & Visual QA Gate
│   │   │   └── copy.md                      # Mute-button copy & pre-AI naming
│   │   ├── scripts/
│   │   │   ├── brief.py                     # Design intelligence & ENAMEL.md memory engine
│   │   │   └── audit.py                     # Zero-dep OKLCH, WCAG, motion & Craft Score auditor
│   │   ├── adapters/                        # Optional platform & harness layer
│   │   │   ├── web-css.md
│   │   │   ├── native-mobile.md
│   │   │   ├── compile_tokens.py
│   │   │   ├── export_harness.py            # Cursor, Copilot, Windsurf, Cline, Codex & Claude hook
│   │   │   └── examples/
│   │   │       ├── quiet-compose.kt
│   │   │       └── quiet-swiftui.swift
│   │   └── examples/
│   │       └── before-after.html
│   ├── enamel-web/SKILL.md
│   ├── enamel-polish/SKILL.md
│   ├── enamel-copy/SKILL.md
│   └── enamel-native/SKILL.md
├── evals/
│   └── trigger-evals.json                   # 30 positive + 22 negative trigger evals
├── tests/
│   └── test_enamel.py                       # Zero-dependency unittest suite
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE
```

## License

[MIT](LICENSE)
