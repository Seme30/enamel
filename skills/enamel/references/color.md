# Enamel Color Laws

AI models fail at color in a predictable way: they pick hyper-specific,
over-saturated combinations no human would mix in daylight (midnight indigo +
glowing periwinkle + neon amber + gradient headlines + colored drop shadows).

Humans can be **bold and colorful** without tripping the AI-slop alarm by
following one rule: **treat color like physical enamel or gouache pigment, not
RGB light.**

---

## The Paint-Tube Test

Before accepting any color:
1. **Could you buy it as matte paint or ceramic glaze?** If it looks like a
   laser or a gaming keyboard, pull down saturation and shift slightly warm.
2. **Does it stand alone as a flat fill?** If a surface only looks interesting
   with a `linear-gradient(...)` or colored `box-shadow` glow, the base color is
   wrong.
3. **Is every dark/light neutral slightly warm or honest?** Avoid sterile
   `#000000` / `#0F172A` Tailwind slate on marketing pages unless an industrial
   brief demands it. Prefer warm ink (`#1E1A17`), paper (`#FFFDF8`), cream
   (`#FBF6EC`), or ivory (`#F7F6F2`).

---

## Mode A: Showcase / Web Palettes (Colorful)

Colorful does **not** mean chaotic. You can use 6–8 vibrant colors on a single
page when they share the same chalky, daylight value range and sit against one
warm ink and one deep anchor color.

### Reference Sunlit Enamel Set
```css
:root {
  /* Paper & Ink */
  --cream:    #FBF6EC;
  --paper:    #FFFDF8;
  --ink:      #1E1A17;
  --muted:    #5A5046;

  /* Matte Daylight Pigments (one solid fill per vessel/band) */
  --sun:      #F8DF83;
  --marigold: #F6CF57;
  --sky:      #9ACBE6;
  --coral:    #EB7F64;
  --rose:     #EBA69B;
  --sage:     #AFCE98;
  --peach:    #F5BFA0;
  --lilac:    #DFC3DA;

  /* Single Deep Anchor (primary CTA & links) */
  --cobalt:   #1E4282;
}
```

**Why this works:**
- Every pigment is flat, slightly warm, and readable with `--ink` (`#1E1A17`).
- No two neon colors fight each other; `--cobalt` is the only dark chromatic
  anchor.
- Each section or card carries **one solid pigment**—never a multi-color wash.

---

## Mode B: Utility / App Palettes (Quiet)

In daily-use apps, the user's documents, photos, messages, or data are the
color. Chrome should step back like a clean desk.

### Reference Paper & Navy Set

| Role | Light | Dark |
| --- | --- | --- |
| Canvas ground | `#F7F6F2` (Ivory) | `#12151C` (Charcoal) |
| Surface / card | `#FFFFFF` (Paper) | `#1B202B` (Slate Ink) |
| Primary text | `#172030` (Ink) | `#F3F4F6` (Off-white) |
| Secondary text | `#68707E` (Muted) | `#9CA3AF` (Muted) |
| Hairline border | `#E6E4DC` | `#2B3242` |
| Primary action | `#1B3B73` (Oxford Navy) | `#3B66B8` |
| Soft tint | `#ECF1FA` | `#222F49` |
| Earned accent | `#E59A1A` (Amber) | `#F5AD32` |

**Rules for App Color:**
- **1 primary, 1 earned accent.** Use the accent only for active highlights,
  badges that matter, or real status—never for random decorative borders.
- **No gradient backgrounds on scaffolds, buttons, or headers.**
- **No colored glow shadows.** Use hairline 1px borders or subtle neutral
  elevation (`rgba(0, 0, 0, 0.08)`).

---

## Banned AI-Slop Color Habits

- `background: linear-gradient(90deg, ...); -webkit-background-clip: text; color: transparent;`
- Purple-to-cyan or blue-to-pink SaaS hero gradients (`#6366F1` -> `#06B6D4`)
- Glowing colored shadows (`box-shadow: 0 0 40px rgba(59, 102, 184, 0.35)`)
- 4+ competing accent colors inside a single settings card or modal
- Lore-heavy dark themes with blue-tinted blacks (`#06091A`) and neon yellow
  text everywhere
