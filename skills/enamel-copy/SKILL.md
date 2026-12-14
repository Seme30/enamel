---
name: enamel-copy
description: >-
  Mute-button copywriting and pre-AI product naming lens for Enamel. Use when
  cutting AI UI bloat, deleting // EYEBROW labels, hype badges, buzzwords,
  motivational clutter, or redundant button/card subtitles, writing crisp
  2-word labels and headlines, or choosing grounded single-noun product names.
  Do not use for backend logs, API schemas, or legal contracts.
license: MIT
compatibility: Zero-dependency copywriting and naming lens; Python 3.10+ stdlib only for optional audit.py verification.
metadata:
  author: Arkias
  version: "2.4.0"
  repository: https://github.com/Seme30/enamel
  category: ux-copywriting
---

# Enamel Copy — Start Silent, Earn Every Word

A focused copywriting and naming lens for `enamel`. Use it whenever an interface feels wordy, over-explained, or named by a marketing committee.

> **Running the scripts:** run every command from the user's project root. `<enamel>` stands for the folder holding the core `enamel` skill's `SKILL.md` (for example `~/.claude/skills/enamel`), which is `../enamel` next to this skill. Substitute the real path; never `cd` into the skill folder, and always write `ENAMEL.md` to the project root. On Windows, use `py -3` wherever a command says `python3`.

## Rules (Full Reference: `../enamel/references/copy.md`)

1. **Start silent.** Remove every paragraph, subtitle, tooltip, and helper line first. Add a word back only when a real human would genuinely stall without it.
2. **Hard word budgets:**
   - Primary display line: 2–6 words.
   - Button or action label: 1–3 concrete verbs (`Order a loaf`, `Open kiln`, `Press leaf`).
   - Empty state: 1 honest sentence + 1 action.
   - Decorative `// EYEBROW` tags above headings: **0**.
   - Social proof: only real, attributable quotes or logos. No star rows or "trusted by 10,000+ teams".
   - Emoji as icons in headings, buttons or links: **0**.
3. **Never narrate the obvious.** If the button reads `Save`, do not add *"Click here to securely save your progress to the cloud."*
4. **Ban AI buzzwords and hype.** Delete `seamless`, `elevate`, `unlock`, `empower`, `next-gen`, `effortless`, `AI-powered`, `hyper-personalized`, `cutting-edge`, `unprecedented`, `game-changer`, `workflow`, `transform your`.
5. **Pre-AI Naming:** Choose a single real-world noun from craft, geology, botany, light, or the human body (`Enamel`, `Kiln`, `Hearth`, `Loom`, `Marrow`, `Vellum`, `Chalk`, `Reed`). Ban `[Vibe]+[Tech]` compounds (`LuminaFlow`, `AuraCraft`, `NexusAI`, `PixelSpark`).

## Verification

```bash
python3 <enamel>/scripts/audit.py <target> --mode web
```
