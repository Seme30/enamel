# Enamel Web (Showcase Mode)

For marketing sites, product homepages, portfolios, and editorial pages.

---

## 1. Handwritten Semantic CSS Over Utility Soup

Skip Tailwind on bespoke showcase pages. Write plain CSS (or CSS Modules) with
named pigment variables and semantic classes.

Why:
- Utility-class walls push models toward identical `max-w-7xl mx-auto px-4`
  SaaS clones.
- Semantic CSS lets you tune typography, easing, curvature, and whitespace in
  one clean stylesheet without 18 classes on every `<div>`.

```css
:root {
  --cream: #FBF6EC;
  --paper: #FFFDF8;
  --sun: #F8DF83;
  --cobalt: #1E4282;
  --ink: #1E1A17;
  --muted: #5A5046;
  --serif: 'Iowan Old Style', 'Palatino Linotype', Georgia, serif;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
}
```

---

## 2. Full-Bleed Fluid Composition (No Fixed-Width Boxes)

Do not trap the whole page inside a centered `1200px` box with gray borders.
Let bands run edge-to-edge (`width: 100%`) and scale with the viewport:

- **Horizontal margins:** `padding-inline: 4.5vw;` (or `clamp(18px, 4.5vw, 72px)`).
- **Fluid display type:** `font-size: clamp(54px, 7vw, 112px); line-height: 0.96; letter-spacing: -0.04em;`
- **Editorial accent:** Pair a strong sans-serif headline with a single italic
  serif emphasis word (`em { font-family: var(--serif); font-style: italic; font-weight: 400; color: var(--cobalt); }`).
- **Band transitions:** Separate full-bleed color bands with clean curved SVG
  waves or direct color shifts—not `1px solid #334155` horizontal dividers.

---

## 3. Tactile Shapes Over Uniform 3-Column Bento Cards

Instead of 6 identical rectangular cards with an icon, a title, and a 3-line
paragraph:
- **Expanding color arches** (`border-radius: 260px 260px 46px 46px; flex: 1;`,
  expanding to `flex: 1.65` on hover) each framing a looping product clip and a
  1-word label.
- **Drifting real screenshots** inside tinted vessels with slight physical
  rotation (`-6deg` / `+6deg`) that straighten on hover (`rotate(0deg) scale(1.06)`).
- **Sticker orbs** for a single concrete proof point (`12 MB -> 1.4 MB`),
  floating in open air rather than stacked in a KPI strip.
- **Tactile pill clouds** when displaying real items (languages, file formats,
  tools) where each pill carries one soft pigment fill.

---

## 4. Motion Restraint

- One spring-like ease curve across the whole site: `cubic-bezier(0.22, 1, 0.36, 1)`.
- Subtle idle float (`8–10px` over `8–13s`) only on decorative organic pools or
  satellite frames; never bounce primary text or buttons.
- Respect `@media (prefers-reduced-motion: reduce)` by disabling ambient drift.

---

## 5. Responsive Collapse

Fluid layouts still need honest mobile breakpoints (`@media (max-width: 900px)`):
- Collapse asymmetric 2-column hero grids (`0.84fr 1.16fr`) to a single column.
- Turn hover-expanding arches into a clean 2-column grid or horizontal swipe row.
- Hide purely decorative satellite stickers if they crowd the main video/CTA on
  small screens.
