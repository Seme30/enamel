---
name: enamel-app
description: >-
  Calm, straightforward native app UI design for Android Jetpack Compose, iOS
  SwiftUI, Flutter, and React Native. Use when designing or redesigning mobile
  or desktop application themes, screens, navigation docks, or component systems
  to eliminate synthetic AI gradients, glow shadows, and cluttered copy.
---

# Enamel App (Utility Mode)

An app is a daily workbench, not a marketing billboard. Keep chrome quiet so
the user's own documents, photos, and tasks carry the visual richness.

## Rules

1. **Quiet ground, crisp paper.** Use warm ivory (`#F7F6F2`) in light mode and
   calm charcoal (`#12151C` or `#161514`) in dark mode—never pure `#000000` or
   electric midnight blue (`#06091A`). Separate cards with 1dp hairline borders
   instead of heavy shadows.
2. **One primary, one earned accent.** Pick one steady primary action color and
   one warm highlight used sparingly for active state or meaningful badges.
3. **Zero gradient chrome.** Do not put `Brush.linearGradient`, `LinearGradient`,
   tinted glow shadows, or unprompted `.ultraThinMaterial` glass cards on app
   bars, scaffolds, or action buttons.
4. **Direct entry & thumb ergonomics.** Open straight into the user's library
   or primary tool—no welcome carousels or marketing banners. Keep primary
   actions in the bottom thumb zone.
5. **Show content, skip subtitles.** Use real document/photo thumbnails instead
   of giant generic icons, and delete helper sentences under obvious rows
   (`Merge PDF`, `Export`, `Settings`).

## Commands

Compile native theme tokens (Compose, SwiftUI, Flutter, React Native, `DESIGN.md`):
```bash
python3 ../enamel/scripts/compile_tokens.py --palette sunlit --mode utility --targets compose swiftui flutter rn design-md --out ./theme
```

Audit native mobile code:
```bash
python3 ../enamel/scripts/audit.py ./app/src --mode app
```

See [../enamel/references/app.md](../enamel/references/app.md) and
[../enamel/examples/utility-compose.kt](../enamel/examples/utility-compose.kt) /
[../enamel/examples/utility-swiftui.swift](../enamel/examples/utility-swiftui.swift).
