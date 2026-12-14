---
name: enamel-native
description: >-
  Optional native mobile adapter lens for the Enamel design system (Jetpack
  Compose, SwiftUI, Flutter, React Native). Use ONLY when building or
  refactoring a native iOS, Android, or cross-platform mobile app screen or
  exporting mobile theme tokens for calm daylight surfaces without noisy dark
  neon chrome or top-bar gradients. Do not use for web HTML/CSS, native runtime
  memory/crash debugging, or backend APIs.
license: MIT
compatibility: Zero-dependency native mobile lens; Python 3.10+ stdlib only for optional compile_tokens.py and audit.py --mode native.
metadata:
  author: Arkias
  version: "2.4.0"
  repository: https://github.com/Seme30/enamel
  category: mobile-design
---

# Enamel Native — Optional Mobile Adapter

An optional platform adapter for the core `enamel` design system. Use this lens **only** when the user asks to design or refactor a native mobile app (Jetpack Compose, SwiftUI, Flutter, or React Native). Do not inject mobile frameworks into web or general design tasks.

> **Running the scripts:** run every command from the user's project root. `<enamel>` stands for the folder holding the core `enamel` skill's `SKILL.md` (for example `~/.claude/skills/enamel`), which is `../enamel` next to this skill. Substitute the real path; never `cd` into the skill folder, and always write `ENAMEL.md` to the project root. On Windows, use `py -3` wherever a command says `python3`.

## Required Sequence

1. **Interpret the prompt first** using `../enamel/references/interpret.md`. Most utility apps choose the **Quiet** posture unless the user asks for an expressive showcase or playful toy.
2. **Keep 85%+ of every screen calm ground** (`#FBF6EC`, `#F8F4EC`, `#F6F7F2`, or `#F4F7FA`). Reserve bold pigment for primary actions, active states, and meaningful status dots—never for decorative chrome.
3. **Follow platform idioms** in `../enamel/adapters/native-mobile.md`:
   - Zero `Brush.linearGradient` / `LinearGradient` on app bars, scaffolds, or backgrounds.
   - Crisp `1dp` / `1pt` warm hairlines instead of heavy elevation drop shadows or accent border stripes.
   - One dominant primary action per screen; zero subtitle lectures beneath titles or buttons.
4. **Optionally compile native tokens** only when requested:
   ```bash
   python3 <enamel>/adapters/compile_tokens.py --palette sunlit --targets compose swiftui --out ./theme
   ```
5. **Audit native files** with:
   ```bash
   python3 <enamel>/scripts/audit.py <target> --mode native
   ```

## Reference Examples

- `../enamel/adapters/examples/quiet-compose.kt`
- `../enamel/adapters/examples/quiet-swiftui.swift`
