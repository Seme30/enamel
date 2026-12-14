# Interpreting User Requests in Design Terms

Great human designers never stamp one aesthetic onto every project. Before
choosing a hex color or opening an editor, translate what the user wants—often
spoken in feelings, metaphors, or plain goals—into concrete spatial, optical,
and typographic decisions.

---

## The 5-Line Creative Brief & Persistent `ENAMEL.md`

Draft this brief before touching code—or generate and persist it as `ENAMEL.md`
at the project root so future sessions remember the exact palette, typography,
floating navigation, and motion physics without drifting:

```bash
python3 <enamel>/scripts/brief.py "a neighborhood sourdough bakery" --write ./ENAMEL.md
```

Matching is English-only. For a request in another language, pass a short English gloss of the subject as well; the original text stays the Subject:

```bash
python3 <enamel>/scripts/brief.py "ለትንሽ የጥርስ ህክምና ክሊኒክ ድህረ ገጽ" --gloss "website for a small dental clinic" --write ./ENAMEL.md
```

If it reports an **open brief** (no preset fits the subject), fill every `TODO(enamel)` marker in `ENAMEL.md` from the subject and its audience, then run `brief.py --check ./ENAMEL.md --brief-only` until it passes. Never substitute a preset you were not given.

```text
Posture:   <Expressive <-> Instrumental> · <Sculptural/Tactile <-> Crisp/Quiet>
Metaphor:  <one physical object, human ritual, or natural surface>
Space:     <spatial architecture from space.md + floating nav from data/navigations.json>
Light:     <light temperature + pigment study from data/palettes.json + type from data/typography.json>
Copy Cut:  <what filler, eyebrows, and redundant labels we refuse to render>
```

---

## Translating Plain Human Words into Design Decisions

| What the User Says | Concrete Enamel Design Translation |
| --- | --- |
| *"Colorful, blissful, alive"* | Use the **60 / 25 / 12 / 3 proportion law**: 60% sunlit warm ground (*ma*), 25% joyful matte-gloss pigments unified under morning sunlight, 12% rich ink & deep anchor, 3% sunlit specular glint. Never saturate 100% of the viewport or use electric RGB neon. |
| *"Unconstrained, floating, not boxed"* | Drop stacked horizontal bands and symmetric columns. Choose an **Atelier Table** (draggable floating objects with inertia), **Z-Plane Editorial Collage** (type interleaving behind and in front of sculptural imagery), or **Orbital Field** with generous open air. |
| *"Extraordinary, sculptural, 3D"* | Never draw thick-stroked flat vector clipart. Use sunlit studio macro photography, generated tactile porcelain/clay/glass imagery, or physical optical CSS layering (directional 135° sunlight sheen, glazed lip highlight, warm umber contact + ambient shadows). |
| *"Straightforward, effortless to use"* | Direct entry into the user's real content (no marketing carousel), primary action in the natural thumb/cursor zone, 1px hairline separation, zero helper sentences under obvious controls. |
| *"Human, warm, personal"* | Show real people and their own words (photos of the actual team or customers, quotes they gave), a plain conversational voice, and small asymmetries where the subject has them. Warmth comes from the subject, not from grain overlays or tilted cards. |
| *"Dark, moody, not sci-fi"* | Warm charcoal/soot (`#171513`) + warm bone ink (`#EFECE6`) + kiln brass or ember accent—never `#06091A` midnight-blue slate or glowing neon borders. |
| *"Editorial, thoughtful"* | Generous negative space, deliberate long-form prose where the reader expects to read, expressive serif/sans contrast, zero hype badges or fake telemetry. |

---

## Four Independent Worked Briefs

### 1. "A home for a neighborhood sourdough & flour mill"
- **Posture:** Expressive · Tactile
- **Metaphor:** Warm stone-milled flour dusted on oak, crust crackling in morning light
- **Space:** *Z-Plane Editorial Collage* — oversized serif headline bleeding across the top, warm loaf photography overlapping the letterforms, daily bake schedule pinned loosely in open margin space
- **Light:** `kiln` — sunlit chalk ground, terracotta crust, warm butter, espresso ink
- **Copy Cut:** No "Artisanal AI-crafted heritage" blurb; just today's bake times and grain origin.

### 2. "A quiet breathwork & sleep companion app"
- **Posture:** Instrumental · Tactile-Soft
- **Metaphor:** Smooth river stone warming in the palm at dusk
- **Space:** *Orbital Field* — one softly breathing sculptural pebble centered in generous open air, surrounded by 3 bare session lengths (`4 min`, `10 min`, `Sleep`)
- **Light:** `dusk` — warm soot ground, bone ink, muted sage & brass glow (zero electric cyan)
- **Copy Cut:** Delete streak counters, motivational quotes, and onboarding slides.

### 3. "A botanical field-notes journal for hikers"
- **Posture:** Instrumental · Crisp/Quiet
- **Metaphor:** Pressed leaves inside a linen field notebook
- **Space:** *Quiet Workbench* — real specimen photos first, crisp date/elevation stamps, thumb-zone `+ Entry` button
- **Light:** `garden` — warm linen ground, crisp paper cards, forest green primary, ochre tag
- **Copy Cut:** Remove welcome banners and explanatory subtitles on obvious fields (`Location`, `Notes`).

### 4. "An interactive monograph for a ceramic artist"
- **Posture:** Expressive · Sculptural
- **Metaphor:** Kiln shelf and sunlit studio worktable
- **Space:** *Sunlit Atelier Table* — draggable glazed vessel photographs, tactile pigment tiles, handwritten firing notes resting at natural angles with a calm `Tidy / Scatter` toggle
- **Light:** `sunlit` / `kiln` daylight studio photography with warm umber cast shadows
- **Copy Cut:** Zero bio clichés; vessel title, clay body, firing temperature, year.

---

## Three Pre-Code Questions

1. **Could you guess the subject with the logo removed?** If not, strengthen the physical metaphor and imagery.
2. **Does this layout look like a stacked row-and-column template?** If yes, break the grid with Z-depth, floating placement, or asymmetric negative space.
3. **Is every word earning its seat?** Cut anything that merely narrates what the eye already sees.
