---
name: enamel-native
description: Optional native mobile adapter lens for the Enamel design system (Jetpack Compose, SwiftUI, Flutter, React Native). Use ONLY when the user is building a native iOS, Android, or cross-platform mobile app and wants Enamel's calm, sunlit daylight surfaces instead of noisy dark neon chrome.
---

# Enamel Native — Optional Mobile Adapter

An optional platform adapter for the core `enamel` design system. Use this lens **only** when the user asks to design or refactor a native mobile app (Jetpack Compose, SwiftUI, Flutter, or React Native). Do not inject mobile frameworks into web or general design tasks.

## Required Sequence

1. **Interpret the prompt first** using `../enamel/references/interpret.md`. Most utility apps choose the **Quiet** posture unless the user asks for an expressive showcase or playful toy.
2. **Keep 85%+ of every screen calm ground** (`#FBF6EC`, `#F8F4EC`, `#F6F7F2`, or `#F4F7FA`). Reserve bold pigment for primary actions, active states, and meaningful status dots—never for decorative chrome.
3. **Follow platform idioms** in `../enamel/adapters/native-mobile.md`:
   - Zero `Brush.linearGradient` / `LinearGradient` on app bars, scaffolds, or backgrounds.
   - Crisp `1dp` / `1pt` warm hairlines instead of heavy elevation drop shadows or accent border stripes.
   - One dominant primary action per screen; zero subtitle lectures beneath titles or buttons.
4. **Optionally compile native tokens** only when requested:
   ```bash
   python3 skills/enamel/adapters/compile_tokens.py --palette sunlit --targets compose swiftui --out ./theme
   ```
5. **Audit native files** with:
   ```bash
   python3 skills/enamel/scripts/audit.py <target> --mode native
   ```

## Reference Examples

- `../enamel/adapters/examples/quiet-compose.kt`
- `../enamel/adapters/examples/quiet-swiftui.swift`
