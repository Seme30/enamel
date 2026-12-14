# Typography as Physical Imprint

Language models default to the exact same typographic uniform: `Inter` or `Roboto` at `16px`, a timid `36px` bold headline, an uppercase `0.15em` eyebrow above it, and `3` lines of gray `14px` text underneath. That uniformity is one of the fastest giveaways of AI-generated UI.

In Enamel, **type is a physical imprint on a real surface**—warm lead type pressed into cotton rag, brass numerals engraved into a sextant ring, or architectural lettering cut into weathering steel.

---

## 1. Choose Voice From the Material (Never Default to Inter)

Before picking a font, check your **Physical Metaphor** from `interpret.md`:

| Material / World | Display Voice | Body / Companion | Mono / Coordinates |
| --- | --- | --- | --- |
| Porcelain, clay, sunlit studio | Optical-size book serif (`Literata`) | Plain sturdy sans (`Work Sans`) | `JetBrains Mono` |
| Observatory, museum, night sky | High-contrast engraved serif (`Cormorant Garamond`) | Same family at `18px+` | `JetBrains Mono` |
| Arid silence, desert, essay | Bone-dry literary serif (`Newsreader`) | Same family, lighter weight | `IBM Plex Mono` |
| Living botanical terrace | Organic editorial serif (`Spectral`) | Crisp humanist sans (`Instrument Sans`) | `IBM Plex Mono` |
| Weathered steel, ruin, monument | Condensed signage grotesk (`Barlow Condensed`) | Neutral warm sans (`DM Sans`) | `DM Mono` |
| Maritime instrument, deep trench | Engineered sans (`IBM Plex Sans`) | Same family, crisp tracking | `Martian Mono` |
| Alpine mist, paper, wind | Light airy grotesk (`Hanken Grotesk` 300) | Airy light sans (`Manrope`) | `Red Hat Mono` |
| Food, bakery, menu board | Variable-width grotesk (`Archivo`) | Neutral warm sans (`DM Sans`) | `DM Mono` |
| Quiet utility workbench | Plain public sans (`Public Sans` / system UI) | Same family | `JetBrains Mono` |

See [../data/typography.json](../data/typography.json) for 10 distinct, ready-to-load pairings with Google Fonts URLs, body size baselines, and optical settings—or run `python3 <enamel>/scripts/brief.py "<your prompt>"` to match a pairing automatically.

### Banned Display Defaults
- **Never** use unstyled `Inter`, `Roboto`, `Open Sans`, `Poppins`, or `Arial` for expressive display headlines. (Neutral system sans is fine for quiet utility apps where the user's own content is the focal point.)
- **Avoid** the faces that became AI's "tasteful" defaults: `Fraunces`, `Instrument Serif`, `Playfair Display`, `Space Grotesk`, `Syne`, `Plus Jakarta Sans`. The auditor warns on them as display faces unless `ENAMEL.md` names one.
- **Don't reach for a serif by reflex.** A serif display is a choice for literary, archival or editorial subjects, not a default for "premium".
- **Never** apply multi-stop neon `background-clip: text` gradients to headlines.
- **Never** stack decorative `// EYEBROW` tags above every section title.

---

## 2. Scale Contrast Creates Space Without Boxes

Weak typographic contrast (`32px` heading over `16px` body = `2:1`) forces designers to add borders, boxes, and background cards just to separate hierarchy. **Strong scale contrast replaces boxes.**

- **Expressive / Editorial Hero Display:** `clamp(3.8rem, 11vw, 12rem)` — `4:1` to `10:1` ratio over body text.
- **Section Cue:** `clamp(2rem, 4.4vw, 3.8rem)` — crisp, unmistakable, zero enclosing container.
- **Body Copy:** `1rem` to `1.125rem` (`16px–18px`; use `1.125rem–1.25rem` for high-contrast serifs like `Cormorant Garamond`). Never shrink readable body prose below `14px`.
- **Tabular Coordinates / Metadata:** `0.72rem` to `0.82rem` in monospace—used sparingly for *real* measurements (elevation, bake time, coordinates, dates), never fake SaaS telemetry.

---

## 3. Optical Math, Variable Axes & Micro-Typography

1. **Tighten tracking as size grows:** Large Latin display type needs negative letter-spacing (`-0.025em` to `-0.045em`) and tight leading (`0.84` to `1.02`) so headlines read as sculpted objects rather than loose strings.
2. **Use variable font axes intentionally:** With `Literata` or `Newsreader`, let `font-optical-sizing: auto` tighten large headlines; with `Archivo`, set width through `font-stretch` instead of picking a separate condensed family. When a font supports `GRAD` (grade), shift grade on hover instead of `font-weight` to prevent horizontal reflow.
3. **Prevent Cumulative Layout Shift (CLS) on monumental display type:** Provide a metric-matched fallback `@font-face` (`size-adjust`, `ascent-override`, `descent-override`) alongside `font-display: swap` so giant hero words do not jump when web fonts arrive:
   ```css
   @font-face {
     font-family: "DisplayFallback";
     src: local("Georgia");
     size-adjust: 104%;
     ascent-override: 92%;
     descent-override: 24%;
   }
   ```
4. **Dark-mode optical compensation (irradiation illusion):** Pale ink on dark mineral grounds (`dusk`, `astrolabe`, `rust`, `fathom`) appears optically heavier than dark ink on daylight paper. Apply `-webkit-font-smoothing: antialiased` specifically on dark themes (avoid forcing it on low-DPI light surfaces), step display weight down by `50–100` where available, or open tracking by `+0.01em`.
5. **Micro-typographic craft & non-Latin safety:**
   ```css
   .display-title {
     font-optical-sizing: auto;
     letter-spacing: -0.035em;
     line-height: 0.92;
     text-wrap: balance;
     hanging-punctuation: first last;
   }

   .editorial-prose {
     max-width: 58ch;
     line-height: 1.56;
     text-wrap: pretty;
   }

   a {
     text-underline-offset: 0.2em;
     text-decoration-thickness: 1px;
   }

   .coordinate,
   .price,
   .metric-val {
     font-variant-numeric: tabular-nums;
   }

   /* Non-Latin & connected scripts: never crush negative tracking */
   :lang(am), :lang(ar), :lang(he), :lang(ja), :lang(zh), :lang(ko) {
     letter-spacing: normal;
     line-height: 1.72;
   }
   ```
6. **No italic tagline under the headline:** A roman headline followed by an italic phrase ("Family law, *handled gently.*") is one of the most recognizable generated hero styles. If the headline needs support, write one plain sentence of real information (hours, price, who it is for) at body size, or nothing.
7. **Respect Contrast Everywhere:** Display text over photography MUST sit over an intentional atmospheric scrim or open sky/shadow zone achieving WCAG AA (`>= 4.5:1` body, `>= 3:1` large display).
