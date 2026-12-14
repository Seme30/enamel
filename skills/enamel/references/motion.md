# Material Motion & Tactile Interaction

AI-generated interfaces fail at motion in two predictable ways: either everything is completely dead and static, or every card floats in with identical slow `transition: all 0.5s ease` bounce choreography that screams template.

In Enamel, **motion obeys physical materials and human hands**—never generic SaaS bounce.

---

## 1. Choreograph Motion From the Physical Metaphor

Before choosing a duration or easing curve, ask what physical weight the surface has:

| Material | Physical Behavior | Enter Curve & Timing | Exit Timing |
| --- | --- | --- | --- |
| **Porcelain / Glazed Ceramic** | Crisp, weighted, settles cleanly with zero rubbery wobble | `cubic-bezier(0.22, 1, 0.36, 1)` · `280ms–380ms` | `170ms ease-in` |
| **Cotton Paper / Linen** | Soft drift, slight rotational settle, wind-responsive sag | `cubic-bezier(0.25, 1, 0.5, 1)` · `400ms–560ms` | `220ms ease-in` |
| **Corten Steel / Cast Iron** | Deliberate cantilever, heavy rotational inertia, zero overshoot | `cubic-bezier(0.16, 1, 0.3, 1)` · `360ms–480ms` | `200ms ease-in` |
| **Water / Glass / Light** | Buoyant drift, damped concentric sonar ripples, atmospheric fade | `cubic-bezier(0.22, 1, 0.36, 1)` · `520ms–780ms` | `280ms ease-in` |
| **Tiny Tactile Spark** *(<= 48px icons/beads only)* | Playful ceramic click or sparkle twinkle | `cubic-bezier(0.34, 1.56, 0.64, 1)` · `300ms–420ms` | `150ms ease-out` |

---

## 2. Hard Timing Budgets & Asymmetric Enter/Exit

- **Direct control feedback** (button hover, active press, chip toggle): **`120ms – 180ms`**
- **Spatial entrances** (drawers, cards, louvers, tab panels): **`260ms – 420ms`** (weighted ease-out)
- **Spatial exits** (closing drawers, dismissing sheets): **35–40% faster (`150ms – 240ms`, ease-in)** so exiting chrome gets out of the user's way immediately
- **Atmospheric shifts** (palette relighting, sky temperature, cloud veils): **`550ms – 800ms`**
- **Ambient idle drift** (floating stone, sunlit dust): **`8s – 14s`**, amplitude `<= 12px`

Never make a user wait `> 300ms` for a direct control to respond.

---

## 3. Non-Negotiable Engineering Guardrails

### A. Interruptibility & Compositor-Only Whitelist
Prefer **CSS transitions** or **physics springs** over `@keyframes` for interactive UI states so reversing a hover or cancelling a drawer mid-flight reverses smoothly instead of snapping.
- **Never use `transition: all` / `transition-all`.** Enumerate exact properties.
- **Stick to GPU-composited properties for 60fps motion:** `transform`, `opacity`, `clip-path`, and subtle `filter`. Avoid animating `width`, `height`, `top`, `left`, or `padding` on hot paths, and never apply blanket `will-change: transform` to dozens of idle elements.

### B. Never Scale In From `scale(0)` (Use Origin-Aligned `0.95` + `@starting-style`)
Nothing physical inflates from a zero-pixel singularity. Anchor `transform-origin` to the trigger and enter from `scale(0.95–0.97)`:
```css
.sheet {
  opacity: 0;
  transform: translateY(10px) scale(0.96);
  transform-origin: bottom center;
  transition:
    opacity 180ms ease-in,
    transform 190ms cubic-bezier(0.4, 0, 1, 1);
}
.sheet.is-open {
  opacity: 1;
  transform: translateY(0) scale(1);
  transition:
    opacity 220ms ease-out,
    transform 340ms cubic-bezier(0.22, 1, 0.36, 1);
}
/* Native <dialog> / popover progressive enhancement */
dialog[open] {
  @starting-style { opacity: 0; transform: translateY(8px) scale(0.97); }
}
```

### C. Pointer-Capability Gating, Touch Targets & Focus-Visible
Gate hover lifts behind `@media (hover: hover) and (pointer: fine)` so touch devices never get stuck hover states, keep every target at least `24×24px` (WCAG 2.2 SC 2.5.8, the minimum) and aim for `44×44px` on touch, and pair press compression with clear keyboard focus:
```css
.ceramic-btn {
  position: relative;
  transition:
    transform 150ms cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 150ms ease,
    background-color 200ms ease;
}
/* Invisible 44px touch expansion for compact ceramic beads */
.swatch-pebble::before { content: ""; position: absolute; inset: -10px; }

@media (hover: hover) and (pointer: fine) {
  .ceramic-btn:hover { transform: translateY(-2px); }
}
.ceramic-btn:active {
  transform: translateY(1px) scale(0.97);
}
.ceramic-btn:focus-visible,
a:focus-visible {
  outline: 2px solid var(--enamel-anchor, currentColor);
  outline-offset: 3px;
}
```

### WCAG 2.2 checks for floating and draggable UI
- **Focus Not Obscured (SC 2.4.11):** a fixed dock, spine, compass or sticky bar must never cover the element that has keyboard focus. Reserve its space with `scroll-padding-top` / `scroll-padding-left` on `html` (equal to the bar's size) and `scroll-margin` on anchored sections.
- **Dragging Movements (SC 2.5.7):** anything that can be dragged also works with single clicks or taps: click to pick up then click to place, arrow buttons, or a "Move to…" menu. Keyboard arrows on the focused item are needed too (SC 2.1.1), but they don't replace the pointer alternative. A `Tidy` reset alone is not an alternative.
- **Target Size (SC 2.5.8):** `24×24px` minimum hit area, or 24px of spacing around smaller targets; inline links in a sentence are exempt.

```css
html { scroll-padding-top: calc(var(--bar-height, 64px) + 16px); }
```

### Core Web Vitals for motion and type
Measure at the 75th percentile of real visits: **INP ≤ 200ms**, **LCP ≤ 2.5s**, **CLS ≤ 0.1**.
- **INP:** drag and spring handlers use pointer events and write only `transform`; never read layout (`getBoundingClientRect`, `offsetTop`) inside `pointermove`. Read once on `pointerdown`, then animate in `requestAnimationFrame`.
- **LCP:** preload the one display font the hero uses when you self-host it (`<link rel="preload" as="font" type="font/woff2" crossorigin>`); with Google Fonts, `preconnect` to both font origins and request only the weights you use, give the hero image `fetchpriority="high"` and explicit `width`/`height`, and don't ship an autoplay hero video by default.
- **CLS:** reserve space for images, embeds and late fonts (see the metric-matched fallback in `typography.md`).

### D. Three Signature Enamel Tactile Micro-Patterns
1. **Single Sun-Vector Coherence:** Tie porcelain specular highlights and cast shadows to one physical light angle (`~135°` upper-left) rather than neon cursor spotlights.
2. **Resting Human Imperfection → Focused Alignment:** Studio artifacts rest at small deterministic human angles (`-3°` to `+3.5°`) and gently straighten toward `0°` on `:hover` / `:focus-visible` for effortless reading.
3. **Glaze Press Compression:** On `:active`, compress cast shadow distance and soften the top inset lip highlight alongside `scale(0.97)` so glazed controls feel physically pressed into the table.

### E. Lightweight Hooke's-Law Spring Drag Physics (With Clean Settle Cutoff)
Every draggable artifact MUST signal itself (`⋮⋮ drag` handle or grab beacon + `cursor: grab` + `touch-action: none`), use `setPointerCapture()`, and stop `requestAnimationFrame` once velocity settles:
```js
// 20-line Hooke's-law spring settle after pointer release
function springTo(el, targetX, targetY, vx = 0, vy = 0) {
  let x = parseFloat(el.dataset.x) || targetX;
  let y = parseFloat(el.dataset.y) || targetY;
  const k = 0.16, damp = 0.78;
  function step() {
    vx = (vx + (targetX - x) * k) * damp;
    vy = (vy + (targetY - y) * k) * damp;
    x += vx; y += vy;
    el.style.transform = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0)`;
    el.dataset.x = x; el.dataset.y = y;
    if (Math.hypot(targetX - x, targetY - y) > 0.35 || Math.hypot(vx, vy) > 0.15) {
      requestAnimationFrame(step);
    }
  }
  requestAnimationFrame(step);
}
```
Wrap scroll-driven depth effects cleanly in `@supports (animation-timeline: view())` so older browsers remain rock-solid.

### F. Vestibular-Safe Reduced Motion & High-Contrast Parity
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
  }
  /* Remove spatial travel; keep calm opacity feedback */
  .sheet, .louver, .artifact {
    transition: opacity 150ms ease !important;
    transform: none !important;
  }
}

@media (prefers-contrast: more) {
  :root { --enamel-hairline: currentColor; }
  .floating-mark, .botanical-dock { backdrop-filter: none; background: var(--enamel-paper); }
}
```
In JavaScript (`requestAnimationFrame` dust streams, sonar loops, parallax), check `window.matchMedia("(prefers-reduced-motion: reduce)").matches` before starting continuous loops.
