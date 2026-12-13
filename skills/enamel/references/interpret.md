# Interpreting User Requests in Design Terms

Great human designers do not stamp the same template onto every brief. Before
picking a hex value or writing a line of CSS, translate what the user asked for
into **concrete design terms**: mode, physical metaphor, pigment family, layout
rhythm, and copy posture.

---

## Step 0: The 5-Line Enamel Brief

Write this brief silently (or concisely to the user) before generating UI code:

```text
Mode:       Showcase (Web) | Utility (App) | Both
Metaphor:   <one physical material, craft object, or human/natural form>
Palette:    <sunlit | ceramic | botanical | maritime | night-paper | custom OKLCH>
Hierarchy:  <what the eye hits first, second, third — real media over text>
Copy Cut:   <what subtitles, eyebrows, and filler cards we refuse to render>
```

Never skip the **Metaphor** line. A real physical or biological metaphor (tooth
enamel & human contour, folded folio paper, kiln terracotta, harbor brass,
woven linen) is what gives a design unforgettable shape instead of generic
rounded rectangles.

---

## Translation Table: Human Words -> Design Decisions

When a user describes a feeling or goal in plain language, translate it like
this:

| What the User Says | What It Means in Enamel Design Terms |
| --- | --- |
| *"Straightforward / easy to use"* | Direct entry (skip onboarding carousels), 1 primary action in the thumb zone, delete every explanatory subtitle under obvious rows, hairline borders over heavy elevation. |
| *"Colorful, not AI slop"* | Showcase mode with 4–6 **matte daylight pigments** (OKLCH chroma `<= 0.22` warm, `<= 0.16` cool), one flat fill per vessel or band, warm ink (`#1E1A17`), zero multi-stop neon gradients or glow shadows. |
| *"Extraordinary / memorable / bold"* | Derive custom organic SVG silhouettes and container geometry directly from the subject's real anatomy or material (e.g., enamel tooth crowns & human hand/figure cutouts, paper folds, archways). Pair massive tight sans display (`clamp()`, `-0.04em`) with one italic serif emphasis word. |
| *"Calm / I use this every day"* | Utility mode: warm ivory (`#F7F6F2`) or warm charcoal (`#161514`) ground, crisp paper cards, 1 steady primary, 1 earned accent, real user thumbnails instead of giant icons. |
| *"Trustworthy / private / serious"* | Warm neutral ground, high-contrast ink (`>= 7:1`), one deep anchor (cobalt, forest, or terracotta), real concrete proof (`12 MB -> 1.4 MB`), zero hype adjectives (`next-gen`, `AI-powered`). |
| *"Playful / editorial / human"* | Slight physical tilt on media frames (`-5deg` / `+5deg`) that straightens on hover, asymmetric grids (`0.85fr 1.15fr`), curved SVG band transitions, tactile sticker orbs. |
| *"Dark mode, not sci-fi"* | Warm soot (`#161514`) + bone text (`#EDEBE6`) + muted brass ochre (`#D9A441`) — zero `#06091A` blue-black and zero glowing borders. |

---

## Domain-to-Design Worked Examples

### 1. "Build a landing page for an offline document scanner"
- **Mode:** Showcase (Web)
- **Metaphor:** Sunlit paper sheets & ink stamps
- **Palette:** `sunlit` (`#F8DF83` sun top, `#FBF6EC` cream ground, `#1E4282` cobalt CTA)
- **Hierarchy:** 3-word display headline + looping real phone video -> 6 expanding color arches with 1-word clip labels -> tilted screenshots
- **Copy Cut:** Zero feature paragraphs, zero `// PRIVACY` eyebrows, replace "fast compression" copy with one orb: `12 MB -> 1.4 MB`.

### 2. "Redesign our mobile PDF library screen"
- **Mode:** Utility (App)
- **Metaphor:** Clean wooden desk with stacked white sheets
- **Palette:** `sunlit` utility (`#F7F6F2` ivory canvas, `#FFFFFF` paper cards, `#1B3B73` Oxford Navy primary, `#E59A1A` Amber accent)
- **Hierarchy:** Real page-1 thumbnails -> short document titles -> thumb-zone `Scan` action
- **Copy Cut:** Remove "Welcome back!" header, remove gradient app bar, remove row subtitles explaining file types.

### 3. "Create a showcase site for Enamel itself"
- **Mode:** Showcase (Web)
- **Metaphor:** Human tooth enamel (luminous ivory outer crown + warm coral gum + human silhouette contours)
- **Palette:** `sunlit` / switcher across all 5 palettes, opening on warm pearl-ivory & living coral/cobalt accents
- **Hierarchy:** Sculpted enamel crown & human figure poster hero -> anatomical cross-section explaining Outer Surface vs. Inner Core -> 5 curved cusp arches -> live token compiler & `audit.py` proof
- **Copy Cut:** Zero SaaS pitch paragraphs; let the silhouette, palette switcher, and terminal diff speak.

### 4. "Design a personal finance & budgeting app"
- **Mode:** Utility (App)
- **Metaphor:** Crisp ledger paper & maritime instrument dial
- **Palette:** `maritime` utility (`#F4F5F7` canvas, `#183B6B` navy primary, `#DF8E38` signal accent)
- **Hierarchy:** Current balance in tabular numerals -> recent transactions as plain hairline rows -> single `+ Add` action
- **Copy Cut:** No "AI financial insights!" cards, no glowing neon sparkline gradients.

---

## Self-Check Before Writing Code

Ask three questions after drafting the 5-line brief:
1. **If you hid the logo, could someone still recognize the subject from its shapes and palette?** (If not, deepen the physical metaphor.)
2. **Did I pick colors a human could mix in matte paint, or synthetic RGB light?** (Run `audit.py` to check OKLCH chroma.)
3. **Can I delete half the text without losing meaning?** (If yes, delete it now.)
