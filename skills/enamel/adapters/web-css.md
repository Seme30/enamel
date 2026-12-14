# Web CSS Adapter (Optional)

When building for the web with Enamel, write clean, handwritten CSS with
semantic custom properties by default.

## Utility CSS (Tailwind) Setting
Utility classes are off by default (`utility_css=false` in the `enamel-meta`
line of `ENAMEL.md`). Turn them on when the user asks for Tailwind or utility
classes, or when the existing codebase already styles with them: pass
`--utility-css` to `brief.py`, or edit the meta line to `utility_css=true`.

With it on, write Tailwind as a careful Tailwind team would. The auditor finds
`ENAMEL.md` on its own and stops warning about long utility class lists. Every
other rule still applies: map the palette and fonts into `tailwind.config` /
`@theme` tokens instead of hardcoded hex values, keep `focus-visible:` rings,
no `transition-all`, and extract a component once a class chain repeats.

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
