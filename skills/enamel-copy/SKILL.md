---
name: enamel-copy
description: >-
  Mute-button UI copywriting and pre-AI naming discipline. Use when writing,
  editing, or reviewing product copy, landing page headlines, mobile screen
  labels, empty states, button text, or naming new tools, themes, and features
  to remove LLM over-explanation and synthetic compound names.
---

# Enamel Copy & Naming

Language models over-explain because text is cheap. Good interfaces stop
talking the second the user knows what to do.

## The Mute-Button Pass

1. **Delete every eyebrow, badge pill, subtitle, and helper sentence.**
2. **Enforce hard budgets:**
   - Hero headline: **2–5 words** (`Paper, set free.`)
   - Hero whisper (optional): **<= 8 words** (`Scan · Sign · Shrink · 100% offline.`)
   - Section heading: **2–4 words** (`Watch it work.`)
   - Visual card / feature label: **1–2 words** (`Forms`, `Ink-Lift`, `Pages`)
   - Action button: **1–3 words** (`Scan`, `Save PDF`)
   - Card subtitle: **0 words** unless removing it leaves the user confused.
3. **Strip banned AI tropes:**
   - `// SECTION` code-comment eyebrows and `AI-POWERED · ZERO CLOUD` pills
   - Empty verbs/adjectives: `effortlessly`, `seamless`, `supercharge`,
     `revolutionize`, `elevate`, `streamline`, `next-generation`, `unlock`
   - Fake telemetry (`99.9% accuracy`, `10x faster`) — replace with real
     measurements (`12 MB -> 1.4 MB`) or cut.
4. **Apply Pre-AI Naming:**
   - Ban two-word `[Vibe]+[Tech]` compounds (`SunlitCraft`, `LuminaFlow`,
     `AuraUI`, `NexusKit`, `SyncPulse`).
   - Use **one concrete, real-world noun** drawn from materials (`Enamel`,
     `Carbon`, `Primer`, `Ochre`), print/craft (`Folio`, `Loupe`, `Press`),
     or real places/actions.

## Verify

```bash
python3 ../enamel/scripts/audit.py <target-dir> --mode auto
```

Full copy tables and examples: [../enamel/references/copy.md](../enamel/references/copy.md).
