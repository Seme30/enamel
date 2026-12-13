# Enamel App (Utility Mode)

For Android (Jetpack Compose), iOS (SwiftUI), React Native, Flutter, and
desktop tools.

An app is a workbench, not a billboard. When a user opens a tool 10 times a
week, theatrical gradients, welcome banners, and glowing cards become visual
noise by day two.

---

## 1. Quiet Ground, Crisp Paper

- **Ground:** Warm ivory (`#F7F6F2`) in light mode, calm charcoal (`#12151C`) in
  dark mode. Never pure `#000000` or electric midnight-blue (`#06091A`).
- **Cards / Surfaces:** Pure white (`#FFFFFF`) in light, `#1B202B` in dark,
  separated by a 1dp hairline (`#E6E4DC` / `#2B3242`) rather than heavy drop
  shadows.
- **One Primary, One Accent:** One steady primary action color (e.g., Oxford
  Navy `#1B3B73` / `#3B66B8`) and one warm earned accent (e.g., Amber
  `#E59A1A` / `#F5AD32`) used sparingly.
- **Zero Gradients on Chrome:** No gradient app bars, no gradient FABs, no
  gradient onboarding hero cards.

---

## 2. Straightforward Navigation & Ergonomics

- **Thumb-zone primary action:** Place the core action where the user's thumb
  already rests (e.g., split floating dock or clean bottom bar with primary
  action separated from navigation).
- **Direct entry:** Launch straight into the user's library, workspace, or
  camera—never behind a 4-slide marketing carousel or a "Welcome to your smart
  hub" banner.
- **Native feel:** Follow platform conventions (continuous squircle corners on
  iOS, clean Material 3 spacing & tactile ripples on Android) instead of forcing
  a custom web-like aesthetic onto mobile OS controls.

---

## 3. Content Speaks; Chrome Whispers

- **Real thumbnails over generic icons:** Show the actual first page of a PDF or
  photo crop instead of a giant colored file-type icon.
- **No explanatory subtitles on obvious rows:** A row labeled `Merge PDF` with a
  clear icon does not need *"Combine multiple PDF files into one unified
  document"* underneath it.
- **Actionable empty states:** One short line (`No documents yet`) + one primary
  button (`Scan`). No cartoon mascot + 3-sentence pep talk.
- **Quiet dialogs & progress:** Flat surface, single spinner tinted with primary,
  short verb (`Saving PDF…`), zero decorative borders.

---

## 4. Platform Token Parity

Keep one shared table of hex values across Android (`Theme.kt`) and iOS
(`AppTheme.swift`) so both apps share identical human character while keeping
native typography (`SF Pro` on iOS, system sans on Android) and native gestures.
