# Changelog

All notable changes to **Enamel** are documented here.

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
