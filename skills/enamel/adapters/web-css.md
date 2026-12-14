# Web CSS Adapter (Optional)

When building for the web with Enamel, skip Tailwind utility walls on
expressive sites and write clean, handwritten CSS with semantic custom
properties.

## Principles
- **Name tokens after physical surfaces and light** (`--ground`, `--paper`,
  `--ink`, `--anchor`, `--glaze-sky`), never generic numbers (`--blue-500`).
- **Use CSS Grid as a coordinate plane, not a box cage:** Overlapping
  `grid-area` spans, sticky depth stages (`position: sticky; height: 100svh`),
  and freeform absolute/transform coordinates let elements float and interleave
  in Z-space cleanly.
- **Physical optical luster:** Layer subtle directional `radial-gradient`
  daylight sheen + `inset` rim highlight + warm umber multi-layered shadows on
  glazed vessels.
- **Respect motion preferences:** Wrap idle drift and scroll-driven animations
  in `@media (prefers-reduced-motion: no-preference)`.

## Optional Token Compilation
```bash
python3 <enamel>/adapters/compile_tokens.py --palette sunlit --targets css design-md --out ./styles
```
