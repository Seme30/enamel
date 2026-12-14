# Native Mobile Adapter (Optional)

For Android (Jetpack Compose), iOS (SwiftUI), Flutter, and React Native.

Native apps can span the full Enamel posture—from calm daily instruments to
joyful, sculptural creative tools—while respecting native platform ergonomics
and OS idioms.

## Principles
- **Quiet ground or sunlit warmth:** Prefer warm ivory (`#FBF6EC` / `#F7F5EE`)
  in light mode and warm charcoal (`#151412` / `#171513`) in dark mode over
  pure `#000000` or cold blue-black `#06091A`.
- **Natural lighting is welcome; synthetic neon is not:** Subtle directional
  shading, soft scrims over photography, and native iOS materials on sheets/bars
  are encouraged. Avoid electric purple-cyan gradients or heavy glowing
  shadows on standard cards and buttons.
- **Direct entry & real content:** Open straight into the user's real entries,
  notes, or canvas—no 4-slide marketing intro or explanatory row subtitles.
- **Shared token parity:** Compile a single palette from
  `../data/palettes.json` so Android and iOS share human character while keeping
  native typography and gestures.

## Optional Token Compilation
```bash
python3 <enamel>/adapters/compile_tokens.py --palette garden --targets compose swiftui --out ./theme
```

See independent reference screens:
- [examples/quiet-compose.kt](./examples/quiet-compose.kt)
- [examples/quiet-swiftui.swift](./examples/quiet-swiftui.swift)
