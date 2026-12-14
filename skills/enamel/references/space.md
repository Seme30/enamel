# Unconstrained Spatial Composition

Whether you write handwritten CSS or Tailwind (`utility_css` in `ENAMEL.md`),
the layout matters more than the syntax. Drop the mental prison utility kits
default to: **stacked horizontal `<section>` stripes containing centered
2-column and 3-column rectangular card grids.**

Treat the viewport as a **physical room, gallery wall, sunlit table, or camera
lens** where **Z-depth, overlap, proximity, scale contrast, negative space
(*ma*), and gentle inertia** create hierarchy instead of boxes and borders.

---

## Eight Spatial Architectures (Choose per Project — Never Repeat One Default)

Architectures 1, 3, 4, 5 and 6 are interactive set pieces. Use them only when
the subject is something people come to explore: a portfolio, an exhibition,
a game, an interactive story. Law, health, finance, government, docs and
most commerce are better served by **8. Editorial Sections** or
**7. Quiet Workbench**, done well. A gimmick added to satisfy a rule is worse
than a plain layout.

### 1. The Sunlit Atelier Table (Floating Tactile Canvas)
- **How it feels:** An open studio worktable where sculptural pieces, prints,
  swatches, and index cards rest at organic angles (`-5°` to `+4°`) with
  generous air between them.
- **How it works:** Artifacts are positioned freely in viewport space (not
  locked into rows), respond to cursor light, and can be **grabbed, dragged
  with spring inertia, and brought to front**—paired with a quiet `Tidy / Scatter`
  control and a graceful touch-card fallback on mobile.
- **Use for:** Design systems, studios, portfolios, craft archives, sensory tools.

### 2. Z-Plane Editorial Collage (Overlapping Print Spread)
- **How it feels:** A sunlit museum monograph where monumental display type
  bleeds off one edge while sculptural imagery threads **behind and in front of**
  the letterforms at different Z-layers (`z: 1` ambient wash, `z: 2` display
  type, `z: 3` sculptural centerpiece, `z: 4` crisp floating callout).
- **How it works:** Use an asymmetric CSS Grid as a *coordinate plane* with
  overlapping `grid-area` spans, or layered absolute/sticky planes with subtle
  `animation-timeline: view()` differential parallax. Zero card borders.
- **Use for:** Brand homes, cultural launches, manifestos, editorial stories.

### 3. Pinned Spatial Journey (Depth Camera)
- **How it feels:** Scrolling moves *through* a continuous scene rather than
  down past rectangles. One focal subject rotates, opens, or separates into
  floating layers in Z-space while concise annotations drift in and out.
- **How it works:** A tall outer track (`220vh–340vh`) containing a
  `position: sticky; top: 0; height: 100svh` stage driven by scroll progress
  (`animation-timeline: scroll()` or a single normalized `--p` variable).
- **Use for:** Product anatomy, material processes, visual storytelling.

### 4. Orbital / Constellation Field (Radial Gravity)
- **How it feels:** One luminous focal object anchored off-center or centrally
  in open air, surrounded by 3–6 floating satellites at uneven organic radii
  (polar coordinates via `cos()` / `sin()` in CSS `calc()`).
- **How it works:** Gentle cursor parallax gives gravitational weight; clicking
  any satellite smoothly brings it into focus while the previous center recedes.
- **Use for:** Sensory apps, music/audio instruments, focused interactive demos.

### 5. Pannable Specimen Wall (2D Studio Canvas)
- **How it feels:** A calm studio wall larger than the screen, explored by
  dragging, trackpad panning, or clicking a miniature corner compass.
- **How it works:** A single GPU-accelerated camera layer
  (`transform: translate3d(var(--cx), var(--cy), 0)`) with inertial damping and
  accessible keyboard/index navigation.
- **Use for:** Collections, visual libraries, moodboards, multi-work archives.

### 6. Diagonal Ribbon & Horizon Drift
- **How it feels:** Staggered objects float along an organic diagonal or slow
  lateral drift—varying heights, never snapped to a rigid flat baseline.
- **How it works:** Continuous tinted atmosphere (no hard section dividers) with
  staggered vertical offsets and optional horizontal scroll-snap galleries.
- **Use for:** Craft sequences, exhibitions, chronological stories.

### 7. Quiet Workbench (Content-First Utility Surface)
- **How it feels:** Calm, uncluttered daylight desk where 85%+ of the viewport
  belongs to the user's real records, notes, canvas, or instruments—zero
  marketing hero, zero decorative chrome.
- **How it works:** Flat warm ground with crisp `1px` hairlines (`--enamel-hairline`),
  a slim floating/pinned index rail or bottom thumb-zone primary action, generous
  padding, and tabular numerals (`tabular-nums`) for real data.
- **Use for:** Native apps, field journals, writing editors, financial ledgers,
  dashboards, daily utility tools.

### 8. Editorial Sections (Conventional Structure, Done Well)
- **How it feels:** A well-set publication: clear sections in the order a
  visitor needs them, one idea per section, nothing to figure out.
- **How it works:** Vertical sections with deliberate rhythm. Vary section
  width, alignment and density instead of repeating one band; give the type
  scale real contrast; use real photography or documents rather than icons;
  put the primary action (call, book, sign in) where it is always reachable.
- **Use for:** Law, health, finance, insurance, government, documentation,
  local services, most commerce: anything people visit to get an answer.

---

## Anti-Template Guardrails

- **Never default to "colored hero -> wave divider -> row of identical cards -> 2-column grid."** Sections are fine; template sameness is not.
- **Let negative space breathe.** At least 45–60% of a showcase viewport should
  be calm, uncluttered sunlit ground (*ma*).
- **Use real tactile motion.** One spring curve (`cubic-bezier(0.22, 1, 0.36, 1)`)
  or lightweight 20-line Hooke's-law spring physics for drags; always honor
  `@media (prefers-reduced-motion: reduce)`.
- **Collapse honestly on small screens.** Freeform desktop canvases should fold
  into uncluttered, touch-friendly stacked decks or horizontal flick trays below
  `860px`—never cramped tiny overlapping elements.
