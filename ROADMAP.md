# Enamel — Ideas & Scaling Roadmap

Draft ideas to evaluate and refine before publishing `v1.0`.

## 1. Curated Pigment Palettes (Beyond One Palette)
Ship 4–6 tested daylight palettes so every Enamel site doesn't look like the same yellow homepage:
- **Sunlit** (cream, marigold, sky, rose, sage, cobalt) — editorial & consumer tools
- **Ceramic** (warm chalk, terracotta, olive, slate blue, charcoal) — studio & architecture
- **Botanical** (linen, moss, butter, plum, warm ink) — food, craft, education
- **Maritime** (salt paper, navy, vermilion, sand, ink) — developer tools & instruments
- **Night Paper** (warm soot `#161514`, bone `#EDEBE6`, ochre `#D9A441`) — calm dark mode without neon

## 2. Smarter `audit.py` Checks
- **OKLCH / saturation guard** — parse hex colors in CSS/Kotlin/Swift and flag hyper-saturated electric RGB combos (e.g., neon purple/cyan) automatically.
- **Subtitle density check** — flag HTML/JSX cards that stack eyebrow + heading + multi-sentence `<p>` + badge pills.
- **Tailwind-to-Enamel report** — detect utility-class density (`> 8` classes on a single element) and suggest semantic tokens.
- **GitHub Action / pre-commit hook** — optional `enamel-check` CI step.

## 3. Framework Token Exports
Generate matching copy-paste starter files from one source `palettes.json`:
- `tokens/web.css` (CSS custom properties)
- `tokens/compose.kt` (Jetpack Compose `ColorScheme`)
- `tokens/swiftui.swift` (SwiftUI adaptive colors)
- `tokens/flutter.dart` (Material 3 `ColorScheme`)

## 4. Modular Sub-Skills (Scale-Up Architecture)
Keep `skills/enamel` as the umbrella skill, and optionally split focused skills inside the same repo:
- `skills/enamel` — core design philosophy + audit
- `skills/enamel-web` — pure CSS landing pages & editorial layouts
- `skills/enamel-app` — Android/iOS native utility UI
- `skills/enamel-copy` — ruthless UI copy trimming & pre-AI naming

## 5. Interactive Showcase Site (`enamel` on GitHub Pages)
Publish a 1-page handwritten-CSS showcase site using Enamel itself:
- Live palette switcher (Sunlit / Ceramic / Botanical / Maritime / Night Paper)
- Interactive Before/After slider comparing AI slop vs. Enamel
- One-click `npx skills add` copy button
