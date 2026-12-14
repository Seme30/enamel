# De-Slop, Steering & Visual Hardening

Most real design work is not greenfield. You inherit a working app or landing page that looks statistically AI-generated: dark `#0F172A` chrome, purple-to-cyan headline gradients, stacked `max-w-7xl` 3-column icon cards, `transition-all` bounce, `// FEATURES` eyebrows, and three sentences explaining every button.

Enamel provides a **5-Dimension Critique Rubric**, **7 surgical steering verbs**, and a **bounded 2-pass Visual QA Gate** so you can transform existing UI without breaking business logic or burning infinite agent turns.

---

## Pre-Edit Critique Card (Use When Asked to Critique or Audit)

Before editing an existing UI, run `audit.py <target> --json > before.json` and score the surface honestly across 5 dimensions (`1–5` each):

```text
Enamel Critique — <surface> (Automated Craft Score: <N>/100)
1. Space & Silhouette (1-5):     Is negative space breathing, or boxed into symmetric rows/columns?
2. Light & Pigment (1-5):        One physical light temperature & 60/25/12/3 ratio, or synthetic neon?
3. Typography & Scale (1-5):     Material-honest display/body contrast, or timid Inter defaults?
4. Tactile Motion & State (1-5): Weighted curves, :focus-visible, reduced motion, honest states?
5. Copy & Signal (1-5):          Earned words & real nouns, or eyebrows, hype pills & filler?
Physical World Coherence:        Do light angle (~135°), shadow tint, motion material, and type voice
                                 all belong to the SAME physical metaphor in ENAMEL.md?
Top 3 Surgical Moves:            <verb 1>, <verb 2>, <verb 3>
```

---

## Seven Surgical Steering Verbs

Match the user's critique to the right steering pass—do not rewrite everything when a focused pass solves the problem:

| Verb | Trigger Signal from User | Exact Surgical Moves |
| --- | --- | --- |
| **`deslop`** | *"Looks AI-generated"*, *"vibe-coded"*, *"fix this SaaS template"* | Run `audit.py <target> --mode auto` first. Delete neon gradients, laser glow shadows, `// EYEBROW` tags, hype pills, AI buzzwords, `transition: all`, and `Inter`/`Roboto` display fonts. Establish or load `ENAMEL.md`. |
| **`unbind`** | *"Too boxed"*, *"too rigid"*, *"everything is rows and columns"* | Replace stacked `<section>` stripes and symmetric 3-column card grids with one spatial architecture from `references/space.md` and one floating nav from `data/navigations.json`. Keep 45–60% calm negative space (*ma*). |
| **`sculpt`** | *"Too timid"*, *"flat"*, *"lacks presence or 3D craft"* | Escalate display-to-body scale contrast (`4:1–10:1`), introduce one directional studio light sheen + warm umber depth, add organic silhouette framing, and anchor a sculptural focal point. |
| **`relight`** | *"Colors feel muddy, synthetic, or flat"* | Unify under one physical daylight or warm-dusk temperature (`data/palettes.json`). Apply the 60 / 25 / 12 / 3 proportion law, warm umber shadows, and subtle porcelain specular luster—never neon glows. |
| **`distill`** | *"Too busy"*, *"too wordy"*, *"over-explained"* | Start silent: strip every card subtitle, helper caption under obvious buttons, fake metric badge, and redundant icon. Keep words only where a human would genuinely stall without them (`references/copy.md`). |
| **`quiet`** | *"Too loud for a daily tool"*, *"calmer app"* | Shift posture toward *Quiet Workbench*: 85%+ calm ground, `1px` warm hairlines, `quiet-rail` or bottom thumb-zone primary action, bold anchor pigment reserved strictly for the primary action and active state. |
| **`harden`** | *"Ship-ready polish"*, *"edge cases"*, *"accessibility"* | Run the **Bounded Visual QA & Edge-Case Gate** below: responsive `1440×900` + `390×844` check, `:focus-visible`, focus never hidden under fixed bars, `>= 24×24px` targets (44px on touch), a click or tap alternative to every drag, safe-area insets, dialog focus traps, empty/loading/error states, and reduced-motion parity. |

---

## Multi-Page Site Migration & Shell Parity

When redesigning or migrating an existing website or web app (not a greenfield single-page experiment), **never stop at the homepage**. Treating a multi-page site as a single landing file with a stub footer is a failed migration.

1. **Inventory Every Route, Nav Item, Flow & Footer Column First:**
   - Before writing HTML/CSS, inspect the live site or codebase and list every:
     - Header/navigation destination and primary CTA
     - Secondary page/route (`/about`, `/pricing`, `/contact`, `/privacy`, `/terms`, `/login`, `/docs`, etc.)
     - Interactive modal, drawer, or inline view swap (e.g., *Watch Demo*, *Contact Sales*, *Start Trial*)
     - Footer column, legal link, and direct contact/social link
   - Lock the inventory into `ENAMEL.md` using:
     ```bash
     python3 <enamel>/scripts/brief.py "<product>" --routes "Home:index.html, About:about.html, Contact:contact.html, Privacy:privacy.html, Terms:terms.html" --write ./ENAMEL.md
     ```
2. **Zero Silent Drops — Parity Plus Dead-Link Repair:**
   - Cutting AI-slop copy (`references/copy.md`) applies to **hype bloat and filler**, never to real navigation destinations, sub-pages, forms, or legal links.
   - Every real destination from the source site must migrate to a working page, real section anchor, or accessible native `<dialog>`.
   - If the source site had dead hash anchors (`href="#about"` with no `#about` element), broken 404 legal links (`/privacy`, `/terms`), or no-op primary buttons, **repair them** into real working pages or dialogs rather than carrying broken links forward or deleting them silently.
3. **Shared Shell Architecture (Consistent Navigation + Full Editorial Footer):**
   - Extract shared design tokens, navigation shell, modal styles, and footer styles into one shared stylesheet (e.g. `shell.css`) or layout component so every migrated page shares the exact same pigment, typography, and light temperature.
   - Every page must mark its active destination (`aria-current="page"`), collapse cleanly below `860px`, and include a complete **Editorial Footer** preserving the site's real Product / Company / Legal / Contact columns (zero 1-line stub footers when the source site had structured site navigation).
4. **Verify Cross-Page Links & Every Route Live:**
   - Run `python3 <enamel>/scripts/audit.py <dir> --mode web --strict` to verify **0 broken relative HTML links**, **0 dead `#anchor` links**, and **0 errors** across all pages. The Craft Score is a floor, not a grade: it only says no *known* anti-pattern was found. A page can score 100 and still look generated, so judge the result by eye against the subject, never by the number.
   - Run `python3 <enamel>/scripts/brief.py --check ./ENAMEL.md` to confirm every route declared in `ENAMEL.md` exists on disk.
   - Click through every migrated route, primary modal/form, and footer link in desktop (`1440×900`) and mobile (`390×844`) viewports.

---

## Refactoring Existing Code Without Breaking Logic

1. **Snapshot behavior & baseline score first:** Preserve all event handlers, state bindings, routes, and form semantics. Save a baseline audit:
   ```bash
   python3 <enamel>/scripts/audit.py <target> --json > ./.enamel-before.json
   ```
2. **Establish `ENAMEL.md`:** If the repo lacks `ENAMEL.md`, generate one via `brief.py --write ./ENAMEL.md` so future PRs don't drift back to slop.
3. **Verify before/after delta & brief drift:**
   ```bash
   python3 <enamel>/scripts/audit.py <target> --brief ./ENAMEL.md --baseline ./.enamel-before.json --strict
   # Targeted domain scan or stdin pipe:
   python3 <enamel>/scripts/audit.py <target> --scope color,visual,motion,copy,links
   cat styles.css | python3 <enamel>/scripts/audit.py - --stdin-ext .css
   ```
   Confirm **0 errors** across all three AI-slop generations (2022 purple-neon, 2025 faux-editorial copy/eyebrows, and 2026 neobrutalist grid/hard-offset shadows).

---

## Bounded Visual QA & Edge-Case Gate (Max 2 Passes)

Never ship expressive or refactored UI based on code reading alone. Run a **bounded verification loop** (at most **2 fix passes** so agents never spin indefinitely):

### Sameness Check (Before Either Pass)
A page that passes every check below can still look like every other Enamel output. That is now the most common failure, and no auditor rule catches it. Answer these by looking at the rendered page, in writing, before calling it done:

1. **Swap the subject.** Would this page look the same for a different subject (a bakery instead of a law firm)? Name what in the layout, color, type and imagery came from *this* subject. If you can't name anything, it is a house-style page.
2. **Justify each interaction.** For every drag, tilt, parallax, cursor effect or floating nav: which user needs it, and what would they lose without it? If the honest answer is "the skill suggested it", remove it.
3. **Check the house defaults.** Does the page use a cream or bone ground, a serif display face, a brass or ochre accent, pastel cards, or ceramic vocabulary ("kiln", "glaze", "porcelain")? Each one needs a reason in `ENAMEL.md` that traces back to the subject. Two or more without reasons means start again from the brief, not polish. The auditor flags the cream + serif + ochre combination as `house-default-stack`; it stays quiet only when ENAMEL.md uses its own custom palette or says why on a `- **House look:**` line, never just because a preset declared the colours. It also flags grain overlays as `noise-overlay`, and blur on more than two surfaces as `glass-everywhere`.
4. **Check the stock parts.** The auditor also warns on `fake-social-proof` (star rows, "trusted by 10,000+ teams" with no source), `emoji-icon` (emoji in headings, buttons, links or list items), `icon-card-grid` (an icon above three or more headings), `uniform-radius-shadow` (the same large radius and shadow on six or more elements), `numbered-section-markers` (01/02 on headings that aren't real ordered steps) and `arrow-link-suffix` (an arrow on most links). Each is fine once, for a reason; as a pattern it reads as a template.
5. **Compare against past outputs.** Open the [showcase worlds](https://github.com/Seme30/enamel/tree/main/docs/worlds) and the last page you built with Enamel side by side with this one. If the navigation, hero arrangement or palette could be swapped between them unnoticed, change the one this subject should own.

### Pass 1 — Render, Responsive & Safe-Area Inspection
- **Desktop (`1440×900`)** and **Mobile (`390×844`)** visual check:
  - Zero broken images (`naturalWidth > 0`, HTTP `200`).
  - Zero unintended text clipping or Z-layer overlap (monumental display type must stay legible beside/over imagery).
  - Zero horizontal overflow (`document.documentElement.scrollWidth <= window.innerWidth`).
  - Use `100svh` / `100dvh` instead of raw `100vh` so mobile browser URL bars never clip heroes; pad bottom floating docks with `padding-bottom: max(16px, env(safe-area-inset-bottom))`.
  - Floating navigation (compass, spine, dock, louvers, depth wire, pennants) never covers interactive buttons or ledger text on scroll.
  - Below `860px`, freeform/draggable tables collapse cleanly into touch-friendly decks.

### Pass 2 — Tactile, Modal, State & Accessibility Hardening
- **Interactive affordances:** Draggable artifacts display clear tactile cues (`⋮⋮ drag`, grab cursor, dashed hover halo, `Tidy` reset); hover transforms are gated behind `@media (hover: hover) and (pointer: fine)` so touch taps never stick; buttons give `120–180ms` press feedback (`scale(0.97)`).
- **Dialogs & drawers:** Use native `<dialog>` or trap keyboard focus inside open drawers, close on `Escape`, return focus to the opener, set `overscroll-behavior: contain`, and mark background inert.
- **Keyboard & contrast:** Tab through every link/control and confirm unmistakable `:focus-visible` rings that no fixed dock or sticky bar covers (`scroll-padding`), `>= 24×24px` hit areas (`44×44px` on touch), a non-drag alternative for every draggable item, and WCAG 2.2 AA contrast (`>= 4.5:1` body, `>= 3:1` large display and UI parts).
- **Core Web Vitals:** INP ≤ 200ms, LCP ≤ 2.5s and CLS ≤ 0.1 at the 75th percentile. No layout reads in `pointermove`, one preloaded display font, no autoplay hero video, and sizes on every image.
- **Honest states & overflow:** Verify empty state (1 honest sentence + 1 action), loading state (calm skeleton or quiet indicator—zero hype copy), error state (plain human recovery), and long names / non-Latin scripts (`text-wrap: balance`, no tight negative tracking on connected scripts).
- **Media query parity:** Confirm `@media (prefers-reduced-motion: reduce)` stops continuous drift/canvas loops and `@media (prefers-contrast: more)` removes low-contrast translucency.
