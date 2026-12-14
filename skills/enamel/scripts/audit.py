#!/usr/bin/env python3
"""Enamel precision anti-AI-slop auditor & Craft Score engine (zero dependencies).

Targets real AI-generated UI smells without blocking sculptural lighting,
porcelain radial sheen, rich mineral pigments, or intentional editorial prose:
  - Gradient headline text & synthetic purple/cyan/pink neon gradients (CSS + Tailwind v3/v4)
  - High-opacity chromatic laser glow shadows (rgba + CSS Color 4 space-separated rgb)
  - Lightness + Chroma + Hue aware OKLCH electric neon detector
  - WCAG 2.2 AA contrast & OKLCH validation on data/palettes.json (--check-palettes)
  - Motion & interaction slop: transition: all, scale(0)/scale: 0 reveals, missing reduced motion
  - Typography & a11y slop: bare Inter/Roboto display fonts, locally unsafe outline: none, #000000 void walls
  - Decorative '// EYEBROW' labels, hype pills, fake telemetry, AI buzzwords & compound names
  - Optional native platform checks (--mode native)
  - Actionable fix hints, file-normalized 0-100 Craft Score, --baseline delta, JSON & SARIF output
  - Inline 'enamel-ignore' and 'enamel-ignore-next-line' suppression support

Exit codes:
  0 — No errors (warnings do not fail unless --strict is passed)
  1 — One or more errors (or warnings under --strict)
  2 — Invalid target, unsupported single file, or bad baseline
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

WEB_EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".astro", ".mdx"}
NATIVE_EXTS = {".kt", ".swift", ".dart"}
SCRIPT_EXTS = {".ts", ".js", ".mjs", ".cjs"}
SOURCE_EXTS = WEB_EXTS | NATIVE_EXTS | SCRIPT_EXTS
CSS_IN_JS_RE = re.compile(r"\bstyled[.(]|\bcss`|\bcreateGlobalStyle\b|\bkeyframes`|\bstyle=\{\{|\bsx=\{\{|\bStyleSheet\.create\b")

SKIP_DIRS = {
    ".git",
    "node_modules",
    "build",
    "dist",
    ".next",
    ".gradle",
    "Pods",
    "DerivedData",
    "__pycache__",
    ".venv",
    "venv",
    ".nuxt",
    ".svelte-kit",
    ".output",
    ".astro",
    ".turbo",
    ".vercel",
    ".netlify",
    ".cache",
    ".parcel-cache",
    ".angular",
    ".docusaurus",
    ".expo",
    ".yarn",
    "out",
    "coverage",
    "storybook-static",
    "bower_components",
    "vendor",
    "target",
}

DEFAULT_PALETTES = Path(__file__).resolve().parent.parent / "data" / "palettes.json"


@dataclass
class Finding:
    file: str
    line: int
    rule: str
    severity: str
    message: str
    snippet: str
    fix: str = ""


# ── Pure-Python sRGB -> OKLCH & WCAG 2.2 Math ─────────────────────────────────

def parse_meta(text: str) -> dict[str, str] | None:
    line = re.search(r"enamel-meta:([^\n]*)", text, re.I)
    if not line:
        return None
    return {k.lower(): v.lower() for k, v in re.findall(r"(\w+)=([^\s`]+)", line.group(1))}


def read_text_any(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    return raw.decode("utf-8-sig", errors="replace")


def use_safe_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")


def parse_hex(color: str) -> tuple[int, int, int] | None:
    s = color.strip().lstrip("#")
    if len(s) == 8 and s.lower().startswith("ff"):
        s = s[2:]
    if len(s) != 6:
        return None
    try:
        return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    except ValueError:
        return None


def srgb_to_linear(channel: int) -> float:
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb_to_oklch(r: int, g: int, b: int) -> tuple[float, float, float]:
    lr, lg, lb = srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b)
    l_ = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m_ = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s_ = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb

    l_c = math.copysign(abs(l_) ** (1 / 3), l_)
    m_c = math.copysign(abs(m_) ** (1 / 3), m_)
    s_c = math.copysign(abs(s_) ** (1 / 3), s_)

    L = 0.2104542553 * l_c + 0.7936177850 * m_c - 0.0040720468 * s_c
    a = 1.9779984951 * l_c - 2.4285922050 * m_c + 0.4505937099 * s_c
    b_val = 0.0259040371 * l_c + 0.7827717662 * m_c - 0.8086757660 * s_c

    C = math.hypot(a, b_val)
    H = math.degrees(math.atan2(b_val, a)) % 360.0
    return L, C, H


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.2126 * srgb_to_linear(r) + 0.7152 * srgb_to_linear(g) + 0.0722 * srgb_to_linear(b)


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    a, b = parse_hex(hex_a), parse_hex(hex_b)
    if a is None or b is None:
        return 0.0
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def is_electric_neon(hex_color: str) -> tuple[bool, float, float, float]:
    """Flag luminous electric RGB neons while allowing deep mineral pigments (cobalt, vermilion, emerald)."""
    rgb = parse_hex(hex_color)
    if rgb is None:
        return False, 0.0, 0.0, 0.0
    L, C, H = rgb_to_oklch(*rgb)
    if L > 0.62 and C > 0.265:
        return True, L, C, H
    if 185.0 <= H <= 335.0 and L > 0.56 and C > 0.195:
        return True, L, C, H
    return False, L, C, H


SERIF_FACES = {
    "fraunces", "playfair display", "instrument serif", "literata", "cormorant garamond", "cormorant", "newsreader",
    "spectral", "libre baskerville", "eb garamond", "lora", "dm serif display", "source serif 4", "source serif pro",
    "crimson pro", "crimson text", "georgia", "times new roman", "merriweather", "libre caslon text", "gloock",
}
GROUND_LINE_RE = re.compile(r"background|--[\w-]*(?:ground|bg|paper|surface|canvas|base)\b|\bbg-\[", re.I)
HEX_ANY_RE = re.compile(r"#[0-9a-fA-F]{6}\b")
SERIF_DISPLAY_RE = re.compile(
    r"--(?:enamel-)?font-(?:display|heading|title)\s*:\s*([^;\n}]+)|\b(?:display|heading|title)\s*:\s*\[\s*([^\]\n]+)|<h1\b[^>]*\bfont-serif\b",
    re.I,
)
NOISE_OVERLAY_RE = re.compile(r"feTurbulence|url\([^)\n]*(?:noise|grain)[^)\n]*\)", re.I)
BACKDROP_BLUR_RE = re.compile(r"backdrop-filter\s*:\s*[^;\n]*blur|\bbackdrop-blur(?:-\w+)?\b", re.I)


EMOJI_ICON_RE = re.compile(
    r"<(?:h[1-6]|button|li|a|summary)\b[^>]*>\s*(?:<span\b[^>]*>\s*)?"
    r"(?![\u2605\u2606\u2713-\u2718\u2192])[\U0001F300-\U0001FAFF\u2600-\u27BF]"
)
ICON_HEADING_RE = re.compile(
    r"(?:</svg>|<i\b[^>]*>\s*</i>|<[A-Z]\w*\b[^>]*/>)\s*(?:</(?:div|span)>\s*)?<h[2-4]\b"
)
CARD_KIT_RE = re.compile(r"\brounded-(?:xl|2xl|3xl)\b[^\"'`]*\bshadow(?:-(?:sm|md|lg|xl|2xl))?\b|\bshadow(?:-(?:sm|md|lg|xl|2xl))?\b[^\"'`]*\brounded-(?:xl|2xl|3xl)\b")
SECTION_NUMBER_RE = re.compile(r">\s*0([1-9])\s*(?:[./\u2014\u2013-]+\s*)?</\w+>\s*(?:<[^>]+>\s*)*?<h[1-6]\b|<h[1-6]\b[^>]*>\s*0([1-9])\s*[./\u2014\u2013-]", re.S)
LINK_RE = re.compile(r"<a\b[^>]*>(.*?)</a>", re.S | re.I)


def selector_before(lines: list[str], idx: int) -> str:
    for back in range(idx - 1, max(0, idx - 15), -1):
        if "{" in lines[back - 1]:
            return lines[back - 1]
        if "}" in lines[back - 1]:
            return ""
    return ""


def is_cream(hex_color: str) -> bool:
    rgb = parse_hex(hex_color)
    if rgb is None:
        return False
    L, C, H = rgb_to_oklch(*rgb)
    return L > 0.92 and 0.008 < C < 0.06 and 45 <= H <= 110


def is_ochre_or_terracotta(hex_color: str) -> bool:
    rgb = parse_hex(hex_color)
    if rgb is None:
        return False
    L, C, H = rgb_to_oklch(*rgb)
    return 0.38 < L < 0.84 and C > 0.08 and 25 <= H <= 95


def is_serif_stack(value: str) -> bool:
    first = value.split(",", 1)[0].strip().strip("\"'").lower()
    if first in SERIF_FACES:
        return True
    return bool(re.search(r"(?<!sans-)\bserif\b", value.lower())) and first in {"serif", ""}


def house_default_stack(full_text: str, lines: list[str]) -> tuple[int, str, str] | None:
    cream = None
    for idx, line in enumerate(lines, 1):
        if GROUND_LINE_RE.search(line):
            hit = next((h for h in HEX_ANY_RE.findall(line) if is_cream(h)), None)
            if hit:
                cream = (idx, hit.lower())
                break
    if not cream:
        return None
    serif = False
    for m in SERIF_DISPLAY_RE.finditer(full_text):
        value = m.group(1) or m.group(2)
        if value is None or is_serif_stack(value):
            serif = True
            break
    if not serif:
        return None
    accent = next((h.lower() for h in HEX_ANY_RE.findall(full_text) if is_ochre_or_terracotta(h)), None)
    if not accent:
        return None
    return cream[0], cream[1], accent


def compute_craft_score(findings: list[Finding], files_scanned: int = 1) -> dict:
    errors = sum(1 for f in findings if f.severity == "error")
    warnings = sum(1 for f in findings if f.severity == "warning")
    n_files = max(1, files_scanned)

    per_file: dict[str, dict[str, int]] = {}
    for f in findings:
        slot = per_file.setdefault(f.file, {"errors": 0, "warnings": 0})
        if f.severity == "error":
            slot["errors"] += 1
        else:
            slot["warnings"] += 1

    clean_files = max(0, n_files - len(per_file))
    total_score = clean_files * 100
    file_scores: dict[str, int] = {}
    for fname, counts in per_file.items():
        f_score = max(0, 100 - (counts["errors"] * 12) - (counts["warnings"] * 4))
        file_scores[fname] = f_score
        total_score += f_score

    score = round(total_score / n_files)
    # Never award Museum Craft (>= 95) if any error remains anywhere in the audited set
    if errors > 0:
        score = min(score, 94)

    if score >= 95:
        grade = "Museum Craft"
    elif score >= 80:
        grade = "Honest Human"
    elif score >= 60:
        grade = "Needs Polish"
    else:
        grade = "AI Slop"

    return {
        "score": score,
        "grade": grade,
        "errors": errors,
        "warnings": warnings,
        "files_scanned": files_scanned,
        "clean_files": clean_files,
        "file_scores": file_scores,
    }


# ── Rules (rule_id, severity, pattern, message, fix) ──────────────────────────

WEB_RULES: list[tuple[str, str, re.Pattern[str], str, str]] = [
    (
        "gradient-text",
        "error",
        re.compile(r"(?:-webkit-|webkit)?background-?clip\s*:\s*[\"'`]?text\b|\bbg-clip-text\b", re.I),
        "Gradient headline text detected; use crisp ink or a single anchor pigment.",
        "Remove background-clip: text and set color: var(--enamel-ink) or var(--enamel-anchor).",
    ),
    (
        "synthetic-neon-gradient",
        "error",
        re.compile(
            r"\bbg-(?:gradient|linear)-to-[trbl]{1,2}\b[^\"'`\n]{0,240}?\b(?:from|via|to)-(?:indigo|purple|violet|fuchsia|cyan|pink)-\d{2,3}\b|"
            r"linear-gradient\([^)\n]*(?:#(?:6366f1|8b5cf6|a855f7|06b6d4|22d3ee|ec4899|00f0ff|ff00ff))",
            re.I,
        ),
        "Synthetic neon SaaS gradient detected; prefer natural daylight pigment or subtle porcelain optical sheen.",
        "Replace with a solid mineral pigment from data/palettes.json plus subtle radial optical sheen.",
    ),
    (
        "tailwind-arbitrary-glow",
        "error",
        re.compile(r"\bshadow-\[0_0_(?:2\d|[3-9]\d|\d{3,})px"),
        "Arbitrary glow shadow detected; use layered warm contact/ambient shadows instead.",
        "Use layered warm umber contact + ambient shadows from references/color.md.",
    ),
    (
        "code-eyebrow",
        "error",
        re.compile(r">\s*//\s*[A-Z][A-Z0-9 _-]{2,}\s*<"),
        "Decorative '// EYEBROW' label detected; cut decorative metadata.",
        "Delete the eyebrow node and let the headline and negative space carry hierarchy.",
    ),
    (
        "hype-pill",
        "warning",
        re.compile(r">\s*(?:AI-POWERED|NEXT-GEN|ZERO CLOUD|100% SEAMLESS|BUILT FOR THE FUTURE)[^<]{0,40}<"),
        "ALL-CAPS hype badge detected; state one concrete fact plainly or remove it.",
        "Delete the badge or replace with one verifiable measurement (date, temperature, elevation).",
    ),
    (
        "transition-all",
        "warning",
        re.compile(r"\btransition\s*:\s*[\"'`]?all\b|\btransition-all\b", re.I),
        "Blanket 'transition: all' animates unintended layout properties and causes jank.",
        "List explicit properties: transition: transform 160ms var(--enamel-ease-enter), opacity 160ms ease.",
    ),
    (
        "scale-zero-reveal",
        "warning",
        re.compile(
            r"\bscale\(\s*0(?:\.0+)?\s*\)|\bscale-0\b|"
            r"(?:^|[\s;{])scale\s*:\s*0(?:\.0+)?\s*(?:;|$)|"
            r"initial=\{\{[^}\n]*\bscale\s*:\s*0(?:\.0+)?\b",
            re.I,
        ),
        "Scaling an element from scale(0) reads cartoonish; physical objects never inflate from zero.",
        "Start entrances at scale(0.95) to scale(0.97) combined with opacity: 0.",
    ),
    (
        "slop-display-font",
        "warning",
        re.compile(
            r"--(?:enamel-)?font-(?:display|heading|title)\s*:\s*['\"]?(?:Inter|Geist|Roboto|Poppins|Open Sans|Arial)['\"]?\s*(?:[,;}]|$)|"
            r"\bfont-\[['\"]?(?:Inter|Geist|Roboto|Poppins|Arial)['\"]?\]|"
            r"\b(?:display|heading|title)\s*:\s*\[\s*['\"](?:Inter|Geist|Roboto|Poppins|Open Sans|Arial)\b",
            re.I,
        ),
        "Generic Inter/Geist/Roboto/Poppins/Arial display font detected; choose an expressive material voice.",
        "Pick a curated non-slop pairing from data/typography.json or run scripts/brief.py.",
    ),
    (
        "harsh-void-black",
        "warning",
        re.compile(
            r"background(?:-color)?\s*:(?![^;\n]*rgba?\()[^;\n]*(?:#000(?:000)?\b|\bblack\b)|"
            r"--[\w-]*(?:ground|bg|background|canvas|surface)\s*:\s*#000(?:000)?\b|"
            r"\bbg-black\b(?!/)|\bbg-\[#000(?:000)?\]",
            re.I,
        ),
        "Pure #000000 web canvas reads harsh and synthetic; use warm kiln charcoal or mineral night.",
        "Replace #000000 with warm charcoal (#151412 / #1A1411) or mineral night (#0E121D / #0A181D).",
    ),
    (
        "hard-offset-shadow",
        "warning",
        re.compile(
            r"box-shadow\s*:[^;\n]*(?:[4-9]|\d{2,})px\s+(?:[4-9]|\d{2,})px\s+0(?:px)?(?:\s+0(?:px)?)?(?:\s|,|;|$)|"
            r"\bshadow-\[(?:[4-9]|\d{2,})px_(?:[4-9]|\d{2,})px_0(?:px)?_",
            re.I,
        ),
        "Crisp unblurred hard-offset neobrutalist shadow detected; use layered warm contact/ambient shadows.",
        "Replace hard 0px-blur offset shadow with layered var(--enamel-shadow-contact), var(--enamel-shadow-ambient).",
    ),
    (
        "repeating-stripes-gradient",
        "warning",
        re.compile(r"\brepeating-(?:linear|conic)-gradient\s*\(", re.I),
        "Decorative repeating-gradient stripe fill detected; let calm negative space or material grain breathe.",
        "Remove repeating stripe gradients and rely on proportion, hairline rules, or subtle grain.",
    ),
    (
        "side-tab-border",
        "warning",
        re.compile(r"\bborder-left\s*:\s*(?:[4-9]|\d{2,})px\s+solid\b|\bborder-l-[48]\b", re.I),
        "Thick single-side accent border detected; ordinary cards should not mimic alert callout banners.",
        "Use a refined 1px hairline border or subtle elevation instead of a >= 4px colored side-tab stripe.",
    ),
    (
        "pulsing-dot",
        "warning",
        re.compile(
            r"""class(?:Name)?\s*=\s*["'][^"']*\banimate-(?:pulse|ping)\b[^"']*\b(?:w-[1-3]|h-[1-3]|size-[1-3]|dot|status|badge|pill)\b|"""
            r"""class(?:Name)?\s*=\s*["'][^"']*\b(?:w-[1-3]|h-[1-3]|size-[1-3]|dot|status|badge|pill)\b[^"']*\banimate-(?:pulse|ping)\b""",
            re.I,
        ),
        "Decorative pulsing status dot detected; reserve motion for real live telemetry, not static badges.",
        "Remove animate-pulse/animate-ping from decorative dots or tie motion strictly to live changing state.",
    ),
    (
        "extreme-negative-tracking",
        "warning",
        re.compile(r"\bletter-spacing\s*:\s*-(?:0\.0[6-9]|0\.[1-9]|[1-9]\d*(?:\.\d+)?)em|\bletter-spacing\s*:\s*-(?:[4-9]|\d{2,})px", re.I),
        "Crushed negative letter-spacing detected; keep display tracking natural (-0.015em to -0.04em).",
        "Relax letter-spacing to -0.02em..-0.035em so glyphs breathe cleanly.",
    ),
    (
        "justified-text",
        "warning",
        re.compile(r"\btext-align\s*:\s*justify\b|\btext-justify\b", re.I),
        "Justified web text creates uneven word rivers; use ragged-right alignment with text-wrap: pretty.",
        "Switch to left/start alignment and add text-wrap: pretty on body paragraphs.",
    ),
]

NATIVE_RULES: list[tuple[str, str, re.Pattern[str], str, str]] = [
    (
        "native-pure-black-canvas",
        "warning",
        re.compile(r"(?:scaffoldBackgroundColor|containerColor)\s*[=:]\s*(?:Color\.Black|Color\(0xFF000000\))"),
        "Pure #000000 app canvas detected; consider warm charcoal (#151412 / #171513) for dark mode.",
        "Use Enamel DarkGround (#151412 / #171513) from compile_tokens.py.",
    ),
    (
        "native-neon-shadow",
        "warning",
        re.compile(r"(?:ambientColor|spotColor)\s*=\s*Color\(0xFF(?:6366|8B5C|00F0|FF00|EC48)", re.I),
        "Neon tinted native shadow detected; prefer subtle neutral or warm-tinted depth.",
        "Switch to a 1dp warm hairline border or subtle neutral elevation.",
    ),
]

COPY_RULES: list[tuple[str, str, re.Pattern[str], str, str]] = [
    (
        "ai-buzzword-copy",
        "error",
        re.compile(
            r"\b(?:effortlessly|supercharge|revolutioniz(?:e|ing)|next-generation|"
            r"streamline your workflow|unlock the power|elevate your|game-changer|world-class|"
            r"seamless(?:ly)?\s+(?:experience|workflow|integration))\b",
            re.I,
        ),
        "Over-explained AI marketing phrase detected; name the thing plainly.",
        "Delete hype verbs and state the concrete human object, craft, or action.",
    ),
    (
        "aphoristic-cadence",
        "warning",
        re.compile(
            r"\b(?:it(?:'|’)?s\s+not\s+just\s+[\w\s]{2,28}(?:—|--|,|\.)\s*it(?:'|’)?s\b|"
            r"not\s+a\s+[a-z]+\.\s+a\s+[a-z]+\.|"
            r"less\s+[a-z]+\.\s+more\s+[a-z]+\.)",
            re.I,
        ),
        "Repetitive AI antithesis slogan ('Not X. Y.' / 'It's not just X — it's Y') detected.",
        "State what the product actually does in one direct plain sentence.",
    ),
    (
        "fake-telemetry",
        "warning",
        re.compile(r"\b(?:99\.9%\s+accuracy|10x\s+faster|100x\s+faster)\b", re.I),
        "Generic marketing metric detected; replace with a real concrete detail or remove.",
        "Replace invented telemetry with a real fact or remove the badge.",
    ),
    (
        "ai-compound-name",
        "warning",
        re.compile(
            r"\b(?:Sunlit|Lumina|Aura|Nexus|Velvet|Nova|Quantum|Hyper|Omni|Synth)"
            r"(?:Craft|Flow|UI|Kit|Studio|Grid|Pulse|Mind|Surface|Sync|Hub)\b"
        ),
        "Two-word AI compound name detected; prefer a single grounded pre-AI noun.",
        "Rename with one concrete real-world noun (e.g., Enamel, Kiln, Loom, Silt, Fathom).",
    ),
    (
        "ai-buzzword-word",
        "warning",
        re.compile(
            r"\b(?:empower(?:s|ed|ing)?|elevates?|elevated|effortless|seamless(?:ly)?|next-gen|ai-powered|"
            r"hyper-personali[sz]ed|cutting-edge|unprecedented|game-changing|unlock (?:your|the|new|a)|transform your)\b",
            re.I,
        ),
        "Marketing buzzword from the enamel-copy ban list; say what the thing does.",
        "Replace the word with the concrete action or result it stands for, or delete it.",
    ),
    (
        "fake-social-proof",
        "warning",
        re.compile(
            r"★★★★★|\b(?:trusted|loved|used|chosen) by (?:over |more than )?[\d,.]+\s*[km]?\+?\s*"
            r"(?:teams|companies|customers|users|developers|businesses|people|creators|brands)\b|"
            r"\b(?:join|joined by) (?:over |more than )?[\d,.]+\s*[km]?\+?\s*(?:teams|companies|customers|users|developers|businesses|creators)\b|"
            r"\btrusted by (?:the world's|leading|top|thousands|millions|teams at|industry)\b",
            re.I,
        ),
        "Unsourced social proof (star rows, 'trusted by 500+ teams') reads as fabricated.",
        "Show real, attributable testimonials or logos you have permission to use, or remove the line.",
    ),
]

RULE_SCOPES: dict[str, str] = {
    "gradient-text": "color",
    "synthetic-neon-gradient": "color",
    "oklch-electric-neon": "color",
    "harsh-void-black": "color",
    "tailwind-default-color": "color",
    "palette-oklch": "color",
    "palette-wcag": "color",
    "tailwind-arbitrary-glow": "visual",
    "chromatic-glow-shadow": "visual",
    "hard-offset-shadow": "visual",
    "decorative-grid-bg": "visual",
    "repeating-stripes-gradient": "visual",
    "side-tab-border": "visual",
    "tailwind-utility-wall": "visual",
    "slop-display-font": "type",
    "overused-display-font": "type",
    "extreme-negative-tracking": "type",
    "justified-text": "type",
    "all-caps-body": "type",
    "transition-all": "motion",
    "scale-zero-reveal": "motion",
    "missing-reduced-motion": "motion",
    "pulsing-dot": "motion",
    "bounce-easing": "motion",
    "marquee-no-pause": "motion",
    "house-default-stack": "color",
    "ai-buzzword-word": "copy",
    "fake-social-proof": "copy",
    "emoji-icon": "copy",
    "icon-card-grid": "visual",
    "uniform-radius-shadow": "visual",
    "numbered-section-markers": "copy",
    "arrow-link-suffix": "copy",
    "noise-overlay": "visual",
    "glass-everywhere": "visual",
    "code-eyebrow": "copy",
    "hype-pill": "copy",
    "hero-eyebrow-chip": "copy",
    "label-above-heading": "copy",
    "ai-buzzword-copy": "copy",
    "aphoristic-cadence": "copy",
    "em-dash-overuse": "copy",
    "fake-telemetry": "copy",
    "ai-compound-name": "copy",
    "broken-local-link": "links",
    "dead-hash-anchor": "links",
    "outline-none-unsafe": "quality",
    "skipped-heading": "quality",
    "broken-or-placeholder-image": "quality",
    "unlabeled-control": "quality",
    "enamel-drift-color": "drift",
    "enamel-drift-font": "drift",
    "native-pure-black-canvas": "native",
    "native-neon-shadow": "native",
}
VALID_SCOPES = sorted(set(RULE_SCOPES.values()))

# Matches rgba(r, g, b, a) AND CSS Color 4 rgb(r g b / a)
GLOW_SHADOW_RE = re.compile(
    r"box-shadow\s*:[^;\n]*0\s+0\s+(\d+)px[^;\n]*rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*(?:,|/)\s*([0-9.]+%?)\s*\)",
    re.I,
)
CLASS_ATTR_RE = re.compile(r"""\bclass(?:Name)?\s*=\s*(?:"([^"]+)"|'([^']+)'|\{\s*`([^`]+)`\s*\})""")
WEB_RULE_EXEMPTIONS = {
    "harsh-void-black": re.compile(r"<(?:video|iframe|canvas|img|picture)\b", re.I),
    "scale-zero-reveal": re.compile(r"\b(?:peer|group)-(?:checked|aria-checked|data-\[state=checked\]):scale-|\bdata-\[state=(?:checked|on|open)\]:scale-|\baria-checked:scale-"),
    "side-tab-border": re.compile(
        r"<blockquote\b|\bblockquote\b[^{]*\{|role=[\"']alert|"
        r"[.#\[-](?:[\w-]*-)?(?:alert|error|warning|danger|callout|notice|admonition|toast)(?:[\w-]*)?\b[^{;]*(?:\{|$)",
        re.I,
    ),
}
CLASS_CALL_RE = re.compile(r"\b(?:cn|clsx|cx|twMerge|classNames|classnames)\(((?:[^()]|\([^()]*\))*)\)")
STRING_LITERAL_RE = re.compile(r""""([^"]*)"|'([^']*)'|`([^`]*)`""")
FOCUS_PREFIXES = ("focus:", "focus-visible:", "focus-within:")


def class_token_groups(line: str) -> list[list[str]]:
    groups = [(m.group(1) or m.group(2) or m.group(3) or "").split() for m in CLASS_ATTR_RE.finditer(line)]
    for call in CLASS_CALL_RE.finditer(line):
        tokens: list[str] = []
        for lit in STRING_LITERAL_RE.finditer(call.group(1)):
            tokens.extend((lit.group(1) or lit.group(2) or lit.group(3) or "").split())
        groups.append(tokens)
    return groups


def has_focus_indicator(tokens: list[str]) -> bool:
    return any(t.startswith(FOCUS_PREFIXES) and not t.endswith("outline-none") for t in tokens)
UTILITY_TOKEN_RE = re.compile(
    r"^(?:[a-z]+:)*(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|w|h|min-w|max-w|min-h|max-h|flex|grid|gap|bg|text|border|rounded|shadow|items|justify|space|tracking|leading|font)-"
)
COLOR_HEX_RE = re.compile(r"(?:#([0-9a-fA-F]{6})\b|0x[fF]{2}([0-9a-fA-F]{6})\b)")
CSS_OUTLINE_NONE_RE = re.compile(r"\boutline\s*:\s*(?:none|0)\b", re.I)
KEYFRAMES_RE = re.compile(r"@keyframes\b")
TRANSITION_DECL_RE = re.compile(r"\btransition\s*:")
DISPLAY_SELECTOR_RE = re.compile(r"(?:^|[\s,])(?:h1|h2|\.(?:hero|display|title|headline)[\w-]*)\b[^\{]*\{", re.I)
BODY_SELECTOR_RE = re.compile(r"(?:^|[\s,])(?:body|p|\.(?:prose|article|body)[\w-]*)\b[^\{]*\{", re.I)
DISPLAY_FONT_VAR_RE = re.compile(r"--(?:enamel-)?(?:font-)?(?:display|heading|headline|title)(?:-font)?\s*:\s*([^;\n}]+)", re.I)
CUSTOM_PROP_RE = re.compile(r"(--[\w-]+)\s*:\s*([^;\n}]+)")
OVERUSED_DISPLAY_FACES = {"fraunces", "instrument serif", "playfair display", "space grotesk", "syne", "plus jakarta sans"}
SLOP_FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*['\"]?(?:Inter|Geist|Roboto|Poppins|Open Sans|Arial)['\"]?\s*(?:[,;}]|$)", re.I | re.M)
COMPONENT_MOTION_RE = re.compile(r"<motion\.|\banimate-(?:bounce|pulse|spin|ping)\b")
CUBIC_BEZIER_RE = re.compile(
    r"cubic-bezier\(\s*([+-]?[0-9.]+)\s*,\s*([+-]?[0-9.]+)\s*,\s*([+-]?[0-9.]+)\s*,\s*([+-]?[0-9.]+)\s*\)",
    re.I,
)
FONT_FAMILY_DECL_RE = re.compile(r"font-family\s*:\s*([^;\n}]+)", re.I)
IMG_TAG_RE = re.compile(r"<img\b([^>]*)>", re.I)
IMG_SRC_RE = re.compile(r"""\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
PLACEHOLDER_IMG_RE = re.compile(r"(?:via\.placeholder\.com|placehold\.co|placekitten\.com|picsum\.photos|dummyimage\.com)", re.I)
HEADING_TAG_RE = re.compile(r"<h([1-6])\b", re.I)
EYEBROW_CHIP_RE = re.compile(r"""class(?:Name)?\s*=\s*["'][^"']*\b(?:eyebrow|kicker|hero-badge|hero-pill|hero-chip)\b""", re.I)
GENERIC_FONTS = {
    "serif", "sans-serif", "monospace", "system-ui", "-apple-system",
    "blinkmacsystemfont", "ui-monospace", "ui-sans-serif", "ui-serif",
    "georgia", "inherit", "initial", "unset", "sfmono-regular", "menlo", "consolas",
}


HOUSE_LOOK_RE = re.compile(r"^\s*- \*\*House look:\*\*\s*\S", re.M)


def load_brief_contract(brief_path: Path) -> dict:
    """Parse allowed hex colors and font families from an ENAMEL.md persistent brief."""
    text = read_text_any(brief_path)
    contract_text = re.sub(r"^\s*- \*\*(?:Subject|English gloss):\*\*.*$", "", text, flags=re.M)
    colors = {f"#{h.lower()}" for h in re.findall(r"#([0-9a-fA-F]{6})\b", contract_text)}
    colors.add("#ffffff")

    fonts: set[str] = set()
    for fm in re.finditer(r"--enamel-font-(?:display|body|mono)\s*:\s*([^;\n]+)", text, re.I):
        for part in fm.group(1).split(","):
            name = part.strip().strip("\"'").lower()
            if name and name not in GENERIC_FONTS:
                fonts.add(name)

    meta = parse_meta(text) or {}
    if "palette" in meta and "typography" in meta and DEFAULT_PALETTES.is_file():
        pal_k, typ_k = meta["palette"], meta["typography"]
        try:
            pal_doc = json.loads(DEFAULT_PALETTES.read_text(encoding="utf-8")).get("palettes", {})
            if pal_k in pal_doc:
                p = pal_doc[pal_k]
                for val in (p["ground"], p["paper"], p["ink"], p["muted"], p["hairline"], p["anchor"], p["onAnchor"], p["accent"], p["onAccent"]):
                    colors.add(val.lower())
                for val in p.get("pigments", {}).values():
                    colors.add(val.lower())
                for val in p.get("dark", {}).values():
                    if isinstance(val, str) and val.startswith("#"):
                        colors.add(val.lower())
            typ_path = DEFAULT_PALETTES.parent / "typography.json"
            if typ_path.is_file():
                typ_doc = json.loads(typ_path.read_text(encoding="utf-8")).get("pairings", {})
                if typ_k in typ_doc:
                    t = typ_doc[typ_k]
                    for field in ("display", "body", "mono"):
                        for part in t.get(field, "").split(","):
                            name = part.strip().strip("\"'").lower()
                            if name and name not in GENERIC_FONTS:
                                fonts.add(name)
        except (OSError, KeyError, ValueError):
            pass

    return {
        "colors": colors,
        "fonts": fonts,
        "declared": set(colors),
        "declared_fonts": set(fonts),
        "house_look": meta.get("palette") == "custom" or bool(HOUSE_LOOK_RE.search(text)),
        "path": str(brief_path),
        "utility_css": brief_utility_css(text),
    }


def brief_utility_css(text: str) -> bool:
    return (parse_meta(text) or {}).get("utility_css") == "true"


def find_project_brief(target: Path) -> Path | None:
    start = target.resolve()
    if not start.is_dir():
        start = start.parent
    for folder in (start, *start.parents):
        candidate = folder / "ENAMEL.md"
        if candidate.is_file():
            return candidate
        if (folder / ".git").exists():
            return None
    return None


def preference_contract(brief_path: Path) -> dict:
    try:
        contract = load_brief_contract(brief_path)
    except (OSError, UnicodeDecodeError, ValueError):
        return {"colors": set(), "fonts": set(), "declared": set(), "declared_fonts": set(), "path": str(brief_path), "utility_css": False}
    return {**contract, "colors": set(), "fonts": set()}


def is_laser_glow(match: re.Match[str]) -> bool:
    blur = int(match.group(1))
    r, g, b = int(match.group(2)), int(match.group(3)), int(match.group(4))
    raw_alpha = match.group(5)
    alpha = float(raw_alpha[:-1]) / 100.0 if raw_alpha.endswith("%") else float(raw_alpha)
    return blur >= 20 and alpha >= 0.20 and (max(r, g, b) - min(r, g, b)) >= 45


def has_local_focus_visible(lines: list[str], idx0: int, window: int = 10) -> bool:
    lo = max(0, idx0 - window)
    hi = min(len(lines), idx0 + window + 1)
    return any(":focus-visible" in lines[i] for i in range(lo, hi))


def scan_file(
    path: Path,
    root: Path,
    mode: str,
    brief_contract: dict | None = None,
    scopes: set[str] | None = None,
) -> list[Finding]:
    ext = path.suffix.lower()
    if ext not in SOURCE_EXTS:
        return []
    try:
        full_text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    rel = path.relative_to(root).as_posix() if path != root else path.name
    return scan_text(full_text, rel, ext, mode, path=path, brief_contract=brief_contract, scopes=scopes)


LINE_COMMENT_EXTS = {".js", ".ts", ".mjs", ".cjs", ".jsx", ".tsx", ".scss", ".sass", ".less", ".kt", ".swift", ".dart"}
MARKUP_EXTS = {".html", ".htm", ".vue", ".svelte", ".astro", ".mdx"}
LINE_COMMENT_OPENERS = set(" \t;{}(),=")


def strip_comments(text: str, ext: str) -> str:
    markup = ext in MARKUP_EXTS
    line_comments = ext in LINE_COMMENT_EXTS
    strings = not markup
    out = list(text)
    i, n = 0, len(text)
    quote = ""

    def blank(start: int, end: int) -> None:
        if "enamel-ignore" in text[start:end]:
            return
        for k in range(start, end):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote or (ch == "\n" and quote != "`"):
                quote = ""
            i += 1
            continue
        if strings and ch in "\"'`":
            quote = ch
        elif markup and text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            end = n if end < 0 else end + 3
            blank(i, end)
            i = end
            continue
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            blank(i, end)
            i = end
            continue
        elif line_comments and text.startswith("//", i) and (i == 0 or text[i - 1] in LINE_COMMENT_OPENERS or text[i - 1] == "\n"):
            end = text.find("\n", i)
            end = n if end < 0 else end
            blank(i, end)
            i = end
            continue
        i += 1
    return "".join(out)


def scan_text(
    full_text: str,
    rel: str,
    ext: str,
    mode: str,
    path: Path | None = None,
    brief_contract: dict | None = None,
    scopes: set[str] | None = None,
) -> list[Finding]:
    full_text = strip_comments(full_text, ext)
    lines = full_text.splitlines()
    custom_props = {m.group(1): m.group(2) for m in CUSTOM_PROP_RE.finditer(full_text)}
    findings: list[Finding] = []

    styles_in_script = ext in SCRIPT_EXTS and (
        Path(rel).name.startswith("tailwind.config") or bool(CSS_IN_JS_RE.search(full_text))
    )
    run_web = mode == "web" or (mode == "auto" and (ext in WEB_EXTS or styles_in_script))
    run_native = mode == "native" or (mode == "auto" and ext in NATIVE_EXTS)

    has_reduced_motion = bool(re.search(r"prefers-reduced-motion|useReducedMotion|motion-reduce:|reducedMotion", full_text))
    has_file_ignore_rm = "enamel-ignore: reduced-motion" in full_text
    keyframes_count = 0
    transition_count = 0
    component_motion_count = 0
    in_display_block = False
    in_body_block = False
    in_font_face_block = False
    skip_next = False
    in_ignore_block = False
    has_grid_horiz = False
    has_grid_vert = False
    grid_line_num = 1
    in_script_tag = False

    for idx0, line in enumerate(lines):
        idx = idx0 + 1
        stripped = line.strip()
        if not stripped:
            continue
        if "enamel-ignore-start" in line:
            in_ignore_block = True
            continue
        if "enamel-ignore-end" in line:
            in_ignore_block = False
            continue
        if in_ignore_block:
            continue
        if "enamel-ignore-next-line" in line:
            skip_next = True
            continue
        if skip_next:
            skip_next = False
            continue
        if "enamel-ignore" in line or "data-enamel-ignore" in line:
            continue
        # Skip pure single-line comments (/* ... */, // ..., <!-- ... -->) so explanatory notes never false-positive
        if (
            (stripped.startswith("/*") and stripped.endswith("*/"))
            or stripped.startswith("//")
            or (stripped.startswith("<!--") and stripped.endswith("-->"))
        ):
            continue

        if ext in {".html", ".htm"}:
            if re.search(r"<script\b", line, re.I):
                in_script_tag = True
            if in_script_tag and re.search(r"</script>", line, re.I):
                in_script_tag = False

        for rule_id, sev, pattern, message, fix in COPY_RULES:
            if pattern.search(line):
                findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120], fix))

        if run_web:
            if KEYFRAMES_RE.search(line):
                keyframes_count += 1
            transition_count += len(TRANSITION_DECL_RE.findall(line))
            if COMPONENT_MOTION_RE.search(line):
                component_motion_count += 1

            # Track decorative dual-axis 1px CSS grid wallpaper backgrounds
            if re.search(r"linear-gradient\([^\n]*(?:to\s+right|90deg)[^\n]*1px\s*,\s*transparent\s+1px", line, re.I):
                has_grid_horiz = True
                grid_line_num = idx
            if re.search(r"linear-gradient\([^\n]*(?:to\s+bottom|180deg|0deg)[^\n]*1px\s*,\s*transparent\s+1px", line, re.I):
                has_grid_vert = True
                grid_line_num = idx

            # Lightweight active-selector tracking for heading/display font-family, @font-face & body uppercase checks
            if re.search(r"@font-face\b", line, re.I):
                in_font_face_block = True
            is_font_face_line = in_font_face_block

            if DISPLAY_SELECTOR_RE.search(line):
                in_display_block = True
            if in_display_block and SLOP_FONT_FAMILY_RE.search(line):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "slop-display-font",
                        "warning",
                        "Generic Inter/Geist/Roboto/Poppins/Arial display font detected on heading selector.",
                        stripped[:120],
                        "Pick a curated non-slop pairing from data/typography.json or run scripts/brief.py.",
                    )
                )
            dvm = DISPLAY_FONT_VAR_RE.search(line)
            ffm = dvm or (FONT_FAMILY_DECL_RE.search(line) if in_display_block and not is_font_face_line else None)
            if ffm:
                value = ffm.group(1)
                ref = re.match(r"\s*var\(\s*(--[\w-]+)", value)
                if ref and ref.group(1) in custom_props:
                    value = custom_props[ref.group(1)]
                face = value.split(",", 1)[0].strip().strip("\"'").lower()
                allowed = (brief_contract["fonts"] | brief_contract.get("declared_fonts", set())) if brief_contract else set()
                if face in OVERUSED_DISPLAY_FACES and face not in allowed:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "overused-display-font",
                            "warning",
                            f"'{face}' on a heading is one of AI's default 'tasteful' faces and reads as generated.",
                            stripped[:120],
                            "Pick a pairing from data/typography.json, or name this face in ENAMEL.md if it is a deliberate choice.",
                        )
                    )
            if in_display_block and "}" in line:
                in_display_block = False

            if BODY_SELECTOR_RE.search(line):
                in_body_block = True
            if in_body_block and re.search(r"\btext-transform\s*:\s*uppercase\b", line, re.I):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "all-caps-body",
                        "warning",
                        "All-caps text-transform applied to body/paragraph selector; reserve uppercase for tiny mono labels.",
                        stripped[:120],
                        "Remove text-transform: uppercase from body paragraphs and use natural sentence case.",
                    )
                )
            if in_body_block and "}" in line:
                in_body_block = False

            for rule_id, sev, pattern, message, fix in WEB_RULES:
                if pattern.search(line) and not (
                    rule_id in WEB_RULE_EXEMPTIONS and WEB_RULE_EXEMPTIONS[rule_id].search(line + "\n" + selector_before(lines, idx))
                ):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120], fix))

            # Bounce / elastic overshoot easing detector (cubic-bezier y outside [-0.15, 1.15] or animate-bounce)
            if re.search(r"\banimate-bounce\b", line):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "bounce-easing",
                        "warning",
                        "Cartoony animate-bounce detected; use weighted physical settle curves from references/motion.md.",
                        stripped[:120],
                        "Replace with var(--enamel-ease-enter) (e.g., cubic-bezier(0.22, 1, 0.36, 1)).",
                    )
                )
            else:
                for bm in CUBIC_BEZIER_RE.finditer(line):
                    try:
                        y1, y2 = float(bm.group(2)), float(bm.group(4))
                    except ValueError:
                        continue
                    if y1 > 1.15 or y2 > 1.15 or y1 < -0.15 or y2 < -0.15:
                        findings.append(
                            Finding(
                                rel,
                                idx,
                                "bounce-easing",
                                "warning",
                                f"Exaggerated bounce cubic-bezier ({bm.group(0)}) detected; physical craft settles without rubbery overshoot.",
                                stripped[:120],
                                "Use a grounded deceleration curve like cubic-bezier(0.22, 1, 0.36, 1).",
                            )
                        )

            # Scoped CSS outline: none check (requires :focus-visible within local +-10 lines)
            if CSS_OUTLINE_NONE_RE.search(line) and not has_local_focus_visible(lines, idx0):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "outline-none-unsafe",
                        "error",
                        "CSS focus outline removed without a nearby :focus-visible replacement.",
                        stripped[:120],
                        "Add :focus-visible { outline: 2px solid var(--enamel-anchor); outline-offset: 3px; } next to this rule.",
                    )
                )

            m = GLOW_SHADOW_RE.search(line)
            if m and is_laser_glow(m):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "chromatic-glow-shadow",
                        "error",
                        "High-opacity chromatic glow shadow detected; use layered warm contact/ambient shadows.",
                        stripped[:120],
                        "Replace with var(--enamel-shadow-contact), var(--enamel-shadow-ambient).",
                    )
                )

            # Broken or placeholder <img> tags in HTML/JSX
            if not in_script_tag and "<img" in line.lower():
                for im in IMG_TAG_RE.finditer(line):
                    attrs = im.group(1)
                    sm = IMG_SRC_RE.search(attrs)
                    src_val = (sm.group(1) if sm and sm.group(1) is not None else (sm.group(2) if sm else "")).strip()
                    if not sm or not src_val:
                        findings.append(
                            Finding(
                                rel,
                                idx,
                                "broken-or-placeholder-image",
                                "error",
                                "<img> element has missing or empty src attribute.",
                                stripped[:120],
                                "Provide a real local asset or verified image URL with descriptive alt text.",
                            )
                        )
                    elif PLACEHOLDER_IMG_RE.search(src_val):
                        findings.append(
                            Finding(
                                rel,
                                idx,
                                "broken-or-placeholder-image",
                                "error",
                                f"Generic placeholder image URL detected ('{src_val[:60]}').",
                                stripped[:120],
                                "Replace placeholder stock URLs with real photography or crafted project imagery.",
                            )
                        )

            # Hero eyebrow chip immediately before <h1>
            if EYEBROW_CHIP_RE.search(line):
                lookahead = " ".join(lines[idx0 + 1 : min(len(lines), idx0 + 4)])
                if re.search(r"<h1\b", lookahead, re.I):
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "hero-eyebrow-chip",
                            "warning",
                            "Decorative eyebrow/badge chip stacked directly above <h1>; start silent and let the headline lead.",
                            stripped[:120],
                            "Remove the eyebrow chip above <h1> per references/copy.md.",
                        )
                    )

            # Optional ENAMEL.md font drift check (skip @font-face fallback metric descriptors)
            if brief_contract and brief_contract["fonts"] and not in_script_tag and not is_font_face_line:
                ffm = FONT_FAMILY_DECL_RE.search(line)
                if ffm:
                    raw_val = ffm.group(1).strip()
                    if not raw_val.lower().startswith("var("):
                        primary = raw_val.split(",", 1)[0].strip().strip("\"'").lower()
                        if primary and primary not in GENERIC_FONTS and primary not in brief_contract["fonts"]:
                            findings.append(
                                Finding(
                                    rel,
                                    idx,
                                    "enamel-drift-font",
                                    "warning",
                                    f"Font '{primary}' drifts outside fonts declared in {brief_contract['path']}.",
                                    stripped[:120],
                                    "Use var(--enamel-font-display / --enamel-font-body / --enamel-font-mono) from ENAMEL.md.",
                                )
                            )

            for tokens in class_token_groups(line):
                if "outline-none" in tokens and not has_focus_indicator(tokens):
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "outline-none-unsafe",
                            "error",
                            "Tailwind 'outline-none' used without a focus indicator (focus-visible: or focus: ring/outline) on the same element.",
                            stripped[:120],
                            "Pair outline-none with focus-visible:outline-2 focus-visible:outline-offset-2.",
                        )
                    )
                util_tokens = [t for t in tokens if UTILITY_TOKEN_RE.match(t)]
                if len(util_tokens) >= 10 and not (brief_contract and brief_contract.get("utility_css")):
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "tailwind-utility-wall",
                            "warning",
                            f"Element carries {len(util_tokens)} Tailwind utility classes; consider handwritten semantic CSS.",
                            stripped[:120],
                            "Extract repeated utility chains into semantic CSS classes using --enamel-* tokens.",
                        )
                    )

            if in_font_face_block and "}" in line:
                in_font_face_block = False

        if run_native:
            for rule_id, sev, pattern, message, fix in NATIVE_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120], fix))

        is_data_uri = "data:image/svg+xml" in line
        for hm in COLOR_HEX_RE.finditer(line):
            hex6 = hm.group(1) or hm.group(2)
            flagged, L, C, H = is_electric_neon(f"#{hex6}")
            if flagged:
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "oklch-electric-neon",
                        "warning",
                        f"Color #{hex6.upper()} reads as electric RGB neon (OKLCH L={L:.2f}, C={C:.3f}, H={H:.0f}°); shift toward daylight mineral pigment.",
                        stripped[:120],
                        "Lower OKLCH chroma toward a mineral pigment study in data/palettes.json.",
                    )
                )
            elif brief_contract and brief_contract["colors"] and not is_data_uri:
                hex_lower = f"#{hex6.lower()}"
                if hex_lower not in brief_contract["colors"]:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "enamel-drift-color",
                            "warning",
                            f"Hardcoded color {hex_lower.upper()} drifts outside palette locked in {brief_contract['path']}.",
                            stripped[:120],
                            "Use a CSS token from ENAMEL.md or update ENAMEL.md if this pigment is intentional.",
                        )
                    )

    if run_web and has_grid_horiz and has_grid_vert:
        findings.append(
            Finding(
                rel,
                grid_line_num,
                "decorative-grid-bg",
                "warning",
                "Decorative dual-axis CSS grid-line wallpaper background detected.",
                f"{rel}: remove dual linear-gradient 1px grid wallpaper",
                "Use calm negative space, subtle cotton/mineral grain, or purposeful photography instead of graph-paper wallpaper.",
            )
        )

    if run_web and re.search(r"@keyframes\s+[\w-]*marquee[\w-]*", full_text, re.I):
        if not re.search(r"animation-play-state\s*:\s*paused", full_text, re.I):
            findings.append(
                Finding(
                    rel,
                    1,
                    "marquee-no-pause",
                    "warning",
                    "Auto-scrolling marquee animation detected without an animation-play-state: paused control.",
                    f"{rel}: add hover/focus pause control for marquee",
                    "Add :hover / :focus-within { animation-play-state: paused; } and stop motion under prefers-reduced-motion.",
                )
            )

    if run_web:
        stack = house_default_stack(full_text, lines)
        declared = brief_contract.get("declared", set()) if brief_contract else set()
        chosen = bool(brief_contract and brief_contract.get("house_look"))
        if stack and not (chosen and stack[1] in declared and stack[2] in declared):
            findings.append(
                Finding(
                    rel,
                    stack[0],
                    "house-default-stack",
                    "warning",
                    f"Cream ground {stack[1]}, a serif display face and an ochre/terracotta accent {stack[2]} together are the most-cited 2026 AI look.",
                    f"{rel}: cream + serif + ochre",
                    "Change the ground, the display face or the accent. If the subject really calls for this look, say why in ENAMEL.md on a '- **House look:**' line.",
                )
            )
        noise = NOISE_OVERLAY_RE.search(full_text)
        if noise:
            findings.append(
                Finding(
                    rel,
                    full_text.count("\n", 0, noise.start()) + 1,
                    "noise-overlay",
                    "warning",
                    "Grain or noise overlay detected; texture laid over every page is a common AI tell.",
                    noise.group(0)[:120],
                    "Drop it unless the subject is itself printed or paper (a letterpress, a zine, an archive).",
                )
            )
        for idx, line in enumerate(lines, 1):
            emoji = EMOJI_ICON_RE.search(line)
            if emoji:
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "emoji-icon",
                        "warning",
                        "Emoji used as an icon in a heading, button, link or list item.",
                        line.strip()[:120],
                        "Drop the emoji or use one drawn icon set consistently; let the words carry the meaning.",
                    )
                )
        def line_of(pos: int) -> int:
            return full_text.count("\n", 0, pos) + 1

        icon_heads = list(ICON_HEADING_RE.finditer(full_text))
        if len(icon_heads) >= 3:
            findings.append(
                Finding(
                    rel,
                    line_of(icon_heads[0].start()),
                    "icon-card-grid",
                    "warning",
                    f"An icon sits directly above {len(icon_heads)} headings: the stock icon-title-blurb feature card.",
                    icon_heads[0].group(0)[:120],
                    "Lead with the content itself (a photo, a number, the real example) or drop the icons.",
                )
            )
        kits = list(CARD_KIT_RE.finditer(full_text))
        if len(kits) >= 6:
            findings.append(
                Finding(
                    rel,
                    line_of(kits[0].start()),
                    "uniform-radius-shadow",
                    "warning",
                    f"The same large radius plus shadow appears on {len(kits)} elements; every surface looks like the same card.",
                    kits[0].group(0)[:120],
                    "Vary surfaces by role: hairlines for lists, flat grounds for sections, elevation only for things that float.",
                )
            )
        numbers = [int(m.group(1) or m.group(2)) for m in SECTION_NUMBER_RE.finditer(full_text)]
        if numbers and (len(numbers) < 3 or numbers != list(range(1, len(numbers) + 1))):
            first = SECTION_NUMBER_RE.search(full_text)
            findings.append(
                Finding(
                    rel,
                    line_of(first.start()),
                    "numbered-section-markers",
                    "warning",
                    "01/02-style markers on headings that are not a real step-by-step sequence.",
                    first.group(0)[:120],
                    "Number only real ordered steps (three or more, in order); otherwise drop the numbers.",
                )
            )
        links = [m for m in LINK_RE.finditer(full_text)]
        arrows = [m for m in links if re.search(r"(?:\u2192|&rarr;|->)\s*(?:<[^>]+>\s*)*$", m.group(1).strip())]
        if len(arrows) >= 3 and len(arrows) * 5 >= len(links) * 3:
            findings.append(
                Finding(
                    rel,
                    line_of(arrows[0].start()),
                    "arrow-link-suffix",
                    "warning",
                    f"{len(arrows)} of {len(links)} links end in an arrow; the arrow stops meaning anything.",
                    arrows[0].group(0)[:120],
                    "Keep an arrow only where it means 'leaves this page' or 'next step'; plain links elsewhere.",
                )
            )
        blurs = list(BACKDROP_BLUR_RE.finditer(full_text))
        if len(blurs) > 2:
            findings.append(
                Finding(
                    rel,
                    full_text.count("\n", 0, blurs[2].start()) + 1,
                    "glass-everywhere",
                    "warning",
                    f"Backdrop blur used {len(blurs)} times; frosted glass on many surfaces reads as a template.",
                    blurs[2].group(0)[:120],
                    "Keep blur for at most one or two overlays that sit above moving content; use solid surfaces elsewhere.",
                )
            )

    if run_web and not has_reduced_motion and not has_file_ignore_rm:
        if ext in {".css", ".scss", ".html", ".htm"} and (keyframes_count >= 1 or transition_count >= 4):
            findings.append(
                Finding(
                    rel,
                    1,
                    "missing-reduced-motion",
                    "warning",
                    f"File defines motion ({keyframes_count} @keyframes, {transition_count} transitions) without a prefers-reduced-motion fallback.",
                    f"{rel}: add @media (prefers-reduced-motion: reduce)",
                    "Add @media (prefers-reduced-motion: reduce) collapsing spatial animations per references/motion.md.",
                )
            )
        elif ext in {".tsx", ".jsx", ".vue", ".svelte"} and component_motion_count >= 1:
            findings.append(
                Finding(
                    rel,
                    1,
                    "missing-reduced-motion",
                    "warning",
                    f"Component uses motion ({component_motion_count} motion hook/class hit(s)) without reduced-motion handling.",
                    f"{rel}: add useReducedMotion() or motion-reduce: fallback",
                    "Respect prefers-reduced-motion via useReducedMotion() or Tailwind motion-reduce: variants.",
                )
            )

    if run_web and ext in {".html", ".htm"}:
        if path is not None:
            findings.extend(scan_html_link_integrity(path, lines, rel))
        findings.extend(scan_html_structure_and_prose(full_text, lines, rel))
        findings.extend(scan_unlabeled_controls(full_text, lines, rel))
        findings.extend(scan_label_above_heading(full_text, lines, rel))
    if run_web:
        findings.extend(scan_tailwind_colors(full_text, lines, rel, brief_contract))

    if scopes:
        findings = [f for f in findings if RULE_SCOPES.get(f.rule, "quality") in scopes]

    return findings


TAILWIND_DEFAULT_HEXES = {
    "#eff6ff", "#dbeafe", "#bfdbfe", "#93c5fd", "#60a5fa", "#3b82f6", "#2563eb", "#1d4ed8", "#1e40af", "#1e3a8a",
    "#eef2ff", "#e0e7ff", "#818cf8", "#6366f1", "#4f46e5", "#4338ca", "#3730a3", "#312e81",
    "#8b5cf6", "#7c3aed", "#6d28d9", "#a855f7", "#9333ea",
    "#10b981", "#059669", "#22c55e", "#ef4444", "#dc2626", "#f59e0b", "#0ea5e9", "#06b6d4", "#ec4899",
}
UPPERCASE_RULE_RE = re.compile(r"([^{}]+)\{([^{}]*\btext-transform\s*:\s*uppercase\b[^{}]*)\}", re.I)
LABEL_BEFORE_HEADING_RE = re.compile(
    r"<(div|span|p|small|strong|b|em|i)\b([^>]*)>\s*([^<]{1,48}?)\s*</\1\s*>\s*<h[1-6]\b", re.I
)


def scan_tailwind_colors(full_text: str, lines: list[str], rel: str, brief_contract: dict | None) -> list[Finding]:
    """Flag Tailwind's default accent hexes, the color signature of generated UI."""
    allowed = brief_contract["colors"] if brief_contract else set()
    code = re.sub(r"<script\b[^>]*>.*?</script>", lambda m: "\n" * m.group(0).count("\n"), full_text, flags=re.S | re.I)
    findings: list[Finding] = []
    for idx, line in enumerate(code.splitlines(), 1):
        if "enamel-ignore" in line or (idx > 1 and "enamel-ignore-next-line" in lines[idx - 2]):
            continue
        for m in re.finditer(r"#[0-9a-fA-F]{6}\b", line):
            hex_val = m.group(0).lower()
            if hex_val in TAILWIND_DEFAULT_HEXES and hex_val not in allowed:
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "tailwind-default-color",
                        "warning",
                        f"{hex_val} is a Tailwind default palette color; stock framework hues read as generated.",
                        lines[idx - 1].strip()[:120],
                        "Use the palette from ENAMEL.md or data/palettes.json, or mix a color for the subject.",
                    )
                )
                break
    return findings


def scan_label_above_heading(full_text: str, lines: list[str], rel: str) -> list[Finding]:
    """Flag a short uppercase label sitting directly above a heading, whatever its class is called."""
    upper_classes: set[str] = set()
    for style in re.findall(r"<style\b[^>]*>(.*?)</style>", full_text, flags=re.S | re.I):
        for sm in UPPERCASE_RULE_RE.finditer(style):
            for sel in sm.group(1).split(","):
                last = sel.strip().split()[-1] if sel.strip() else ""
                upper_classes.update(re.findall(r"\.([\w-]+)", last))
    code = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), full_text, flags=re.S | re.I)
    findings: list[Finding] = []
    for m in LABEL_BEFORE_HEADING_RE.finditer(code):
        attrs, text = m.group(2), m.group(3).strip()
        cls = re.search(r"""\bclass\s*=\s*["']([^"']*)["']""", attrs)
        classes = set(cls.group(1).split()) if cls else set()
        letters = re.sub(r"[^A-Za-z]", "", text)
        shouts = len(letters) >= 3 and letters.isupper()
        if not (shouts or classes & upper_classes) or re.search(r"""\baria-hidden\s*=\s*["']true""", attrs, re.I):
            continue
        idx = code.count("\n", 0, m.start()) + 1
        if "enamel-ignore" in lines[idx - 1] or EYEBROW_CHIP_RE.search(lines[idx - 1]):
            continue
        findings.append(
            Finding(
                rel,
                idx,
                "label-above-heading",
                "warning",
                f"Uppercase label '{text}' stacked directly above a heading reads as an AI eyebrow.",
                lines[idx - 1].strip()[:120],
                "Delete the label, or fold the fact it carries into the heading or the text below it.",
            )
        )
    return findings


CONTROL_RE = re.compile(r"<(a|button)\b([^>]*)>(.*?)</\1\s*>", re.I | re.S)
ACCESSIBLE_NAME_ATTR_RE = re.compile(r"\baria-label(?:ledby)?\s*=\s*[\"'][^\"']+[\"']", re.I)
NAMED_IMG_RE = re.compile(r"<img\b[^>]*\balt\s*=\s*[\"'][^\"']+[\"']", re.I)


def scan_unlabeled_controls(full_text: str, lines: list[str], rel: str) -> list[Finding]:
    """Flag <a>/<button> elements with no text, no aria-label(ledby), and no alt-bearing image."""
    findings: list[Finding] = []
    code = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), full_text, flags=re.S | re.I)
    for m in CONTROL_RE.finditer(code):
        attrs, inner = m.group(2), m.group(3)
        if ACCESSIBLE_NAME_ATTR_RE.search(attrs) or NAMED_IMG_RE.search(inner):
            continue
        visible = re.sub(r"<[^>]*\baria-hidden\s*=\s*[\"']true[\"'][^>]*>.*?</[^>]+>", " ", inner, flags=re.S | re.I)
        if re.sub(r"<[^>]+>|&nbsp;|\s", "", visible):
            continue
        idx = code.count("\n", 0, m.start()) + 1
        if "enamel-ignore" in lines[idx - 1]:
            continue
        findings.append(
            Finding(
                rel,
                idx,
                "unlabeled-control",
                "error",
                f"<{m.group(1).lower()}> has no text or aria-label, so screen readers announce nothing (title alone is not reliable).",
                lines[idx - 1].strip()[:120],
                "Give the control visible text, or an aria-label naming what it does or where it goes.",
            )
        )
    return findings


def scan_html_structure_and_prose(full_text: str, lines: list[str], rel: str) -> list[Finding]:
    """Check heading hierarchy jumps and LLM em-dash overuse on HTML documents."""
    findings: list[Finding] = []
    is_full_doc = bool(re.search(r"<!doctype\s+html|<html\b", full_text, re.I))

    if is_full_doc:
        last_level = 0
        in_script = False
        for idx, line in enumerate(lines, start=1):
            if re.search(r"<script\b", line, re.I):
                in_script = True
            if in_script:
                if re.search(r"</script>", line, re.I):
                    in_script = False
                continue
            if "enamel-ignore" in line or "data-enamel-ignore" in line:
                continue
            for hm in HEADING_TAG_RE.finditer(line):
                lvl = int(hm.group(1))
                if last_level > 0 and lvl > last_level + 1:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "skipped-heading",
                            "warning",
                            f"Heading level jumped from <h{last_level}> to <h{lvl}>; keep outline sequential for accessibility.",
                            line.strip()[:120],
                            f"Use <h{last_level + 1}> (styled via CSS class) instead of skipping levels.",
                        )
                    )
                last_level = lvl

    # Em-dash density check on visible prose (strip style/script/svg/tags)
    visible = re.sub(r"<(style|script|svg)[^>]*>.*?</\1>", " ", full_text, flags=re.S | re.I)
    visible = re.sub(r"<(t[dh]|dd|li|span)\b[^>]*>\s*(?:—|&mdash;|&#8212;)\s*</\1>", " ", visible, flags=re.I)
    visible = html_mod.unescape(re.sub(r"<[^>]+>", " ", visible))
    words = visible.split()
    em_dashes = visible.count("—")
    if em_dashes >= 6 and len(words) > 0 and (em_dashes / len(words)) > (1 / 45):
        findings.append(
            Finding(
                rel,
                1,
                "em-dash-overuse",
                "warning",
                f"High em-dash density ({em_dashes} em-dashes across {len(words)} visible words); vary sentence punctuation.",
                f"{rel}: {em_dashes} '—' occurrences in prose",
                "Replace repetitive em-dashes with periods, commas, or shorter sentences.",
            )
        )
    return findings


ANCHOR_TAG_HREF_RE = re.compile(r"""<a\b[^>]*\bhref\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
HTML_ID_RE = re.compile(r"""\b(?:id|name)\s*=\s*(?:"([^"]+)"|'([^']+)')""", re.I)


def extract_html_ids(text: str) -> set[str]:
    ids: set[str] = set()
    for m in HTML_ID_RE.finditer(text):
        val = (m.group(1) or m.group(2) or "").strip()
        if val and "{" not in val and "$" not in val:
            ids.add(val)
    return ids


def scan_html_link_integrity(path: Path, lines: list[str], rel: str) -> list[Finding]:
    """Check relative HTML links and fragment anchors so multi-page migrations never ship 404s or dead anchors."""
    findings: list[Finding] = []
    raw_text = "\n".join(lines)
    is_full_doc = bool(re.search(r"<!doctype\s+html|<html\b", raw_text, re.I))
    local_ids = extract_html_ids(raw_text)
    target_id_cache: dict[Path, set[str]] = {}
    in_script = False

    for idx, line in enumerate(lines, start=1):
        if re.search(r"<script\b", line, re.I):
            in_script = True
        if in_script:
            if re.search(r"</script>", line, re.I):
                in_script = False
            continue
        stripped = line.strip()
        if "enamel-ignore" in line or (stripped.startswith("<!--") and stripped.endswith("-->")):
            continue

        for m in ANCHOR_TAG_HREF_RE.finditer(line):
            href = (m.group(1) if m.group(1) is not None else m.group(2) or "").strip()
            if not href or href == "#":
                continue
            if re.match(r"^(?:https?:|mailto:|tel:|javascript:|data:|blob:|//)", href, re.I):
                continue
            if "{{" in href or "${" in href or "{" in href:
                continue

            if href.startswith("#"):
                frag = href[1:].strip()
                if is_full_doc and frag and frag not in local_ids:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "dead-hash-anchor",
                            "warning",
                            f"Anchor link '#{frag}' points to a missing id in {rel}.",
                            line.strip()[:120],
                            f"Add id=\"{frag}\" to the target section or link to the dedicated migrated page.",
                        )
                    )
                continue

            file_part, frag = (href.split("#", 1) + [""])[:2]
            file_part = file_part.split("?", 1)[0].strip()
            if not file_part or file_part.startswith("/"):
                continue
            if not file_part.lower().endswith((".html", ".htm")):
                continue

            resolved = (path.parent / file_part).resolve()
            if not resolved.is_file():
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "broken-local-link",
                        "error",
                        f"Relative HTML link '{href}' points to missing file '{file_part}'.",
                        line.strip()[:120],
                        f"Create '{file_part}' with the shared Enamel shell or fix the href target.",
                    )
                )
            elif frag:
                if resolved not in target_id_cache:
                    try:
                        target_id_cache[resolved] = extract_html_ids(resolved.read_text(encoding="utf-8", errors="ignore"))
                    except OSError:
                        target_id_cache[resolved] = set()
                if frag not in target_id_cache[resolved]:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "dead-hash-anchor",
                            "warning",
                            f"Cross-page anchor '{href}' references missing id '#{frag}' in '{file_part}'.",
                            line.strip()[:120],
                            f"Add id=\"{frag}\" inside '{file_part}' or update the fragment.",
                        )
                    )
    return findings


def check_palettes(palettes_path: Path) -> list[Finding]:
    data = json.loads(palettes_path.read_text(encoding="utf-8"))
    findings: list[Finding] = []
    rel = palettes_path.name

    for key, p in data.get("palettes", {}).items():
        d = p["dark"]
        colors = {
            "ground": p["ground"],
            "paper": p["paper"],
            "ink": p["ink"],
            "muted": p["muted"],
            "anchor": p["anchor"],
            "accent": p["accent"],
            **p["pigments"],
            "dark.ground": d["ground"],
            "dark.paper": d["paper"],
            "dark.ink": d["ink"],
            "dark.muted": d["muted"],
            "dark.anchor": d["anchor"],
            "dark.accent": d["accent"],
        }
        for cname, chex in colors.items():
            flagged, L, C, H = is_electric_neon(chex)
            if flagged:
                findings.append(
                    Finding(
                        rel,
                        1,
                        "palette-oklch",
                        "error",
                        f"{key}.{cname} ({chex}) reads as electric neon (L={L:.2f}, C={C:.3f}, H={H:.0f}°).",
                        f"{key}.{cname}={chex}",
                        "Reduce OKLCH chroma to stay within natural mineral pigment range.",
                    )
                )

        pairs = [
            ("ink on ground", p["ink"], p["ground"], 4.5),
            ("ink on paper", p["ink"], p["paper"], 4.5),
            ("muted on ground", p["muted"], p["ground"], 4.5),
            ("muted on paper", p["muted"], p["paper"], 4.5),
            ("anchor on ground", p["anchor"], p["ground"], 4.5),
            ("anchor on paper", p["anchor"], p["paper"], 4.5),
            ("onAnchor on anchor", p["onAnchor"], p["anchor"], 4.5),
            ("onAccent on accent", p["onAccent"], p["accent"], 4.5),
        ]
        pigment_text = p["ink"] if p["scheme"] == "light" else p["onAnchor"]
        for pname, phex in p["pigments"].items():
            pairs.append((f"text on pigment.{pname}", pigment_text, phex, 4.5))

        pairs += [
            ("dark.ink on dark.ground", d["ink"], d["ground"], 4.5),
            ("dark.ink on dark.paper", d["ink"], d["paper"], 4.5),
            ("dark.muted on dark.ground", d["muted"], d["ground"], 4.5),
            ("dark.muted on dark.paper", d["muted"], d["paper"], 4.5),
            ("dark.anchor on dark.ground", d["anchor"], d["ground"], 4.5),
            ("dark.anchor on dark.paper", d["anchor"], d["paper"], 4.5),
            ("dark.onAnchor on dark.anchor", d["onAnchor"], d["anchor"], 4.5),
            ("dark.onAccent on dark.accent", d["onAccent"], d["accent"], 4.5),
        ]

        for label, fg, bg, minimum in pairs:
            ratio = contrast_ratio(fg, bg)
            if ratio < minimum:
                findings.append(
                    Finding(
                        rel,
                        1,
                        "palette-wcag",
                        "error",
                        f"{key} {label} ({fg} on {bg}) contrast {ratio:.2f}:1 < {minimum}:1.",
                        f"{key}: {fg} / {bg}",
                        f"Adjust {label} lightness until WCAG 2.2 contrast reaches >= {minimum}:1.",
                    )
                )
    return findings


def to_sarif(findings: list[Finding]) -> dict:
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {"driver": {"name": "Enamel Audit"}},
                "results": [
                    {
                        "ruleId": f.rule,
                        "level": "error" if f.severity == "error" else "warning",
                        "message": {"text": f"{f.message} Fix: {f.fix}" if f.fix else f.message},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": f.file},
                                    "region": {"startLine": f.line},
                                }
                            }
                        ],
                    }
                    for f in findings
                ],
            }
        ],
    }


def collect_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SOURCE_EXTS else []
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(target):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix.lower() in SOURCE_EXTS:
                files.append(p)
    return sorted(files)


def usage_error(args: argparse.Namespace, target: str, message: str) -> int:
    print(f"Error: {message}", file=sys.stderr)
    if args.json:
        print(json.dumps({"target": target, "error": message, "findings": []}, indent=2))
    return 2


def main() -> int:
    use_safe_console()
    parser = argparse.ArgumentParser(description="Audit source files and pigment studies against Enamel rules.")
    parser.add_argument("target", nargs="?", help="File, directory, or '-' to read from stdin")
    parser.add_argument("--mode", default="auto", choices=("auto", "web", "native"), help="Audit mode")
    parser.add_argument("--brief", metavar="ENAMEL_MD", help="Check color and font drift against a persistent ENAMEL.md brief")
    parser.add_argument(
        "--scope",
        help=f"Comma-separated rule domains to include ({', '.join(VALID_SCOPES)})",
    )
    parser.add_argument("--stdin-ext", default=".html", help="File extension hint when reading from stdin '-' (default: .html)")
    parser.add_argument("--check-palettes", nargs="?", const=str(DEFAULT_PALETTES), help="Validate palettes.json WCAG & OKLCH")
    parser.add_argument("--baseline", metavar="JSON_PATH", help="Compare against a previous --json audit snapshot to show Craft Score delta")
    parser.add_argument("--json", action="store_true", help="Emit findings and Craft Score as JSON")
    parser.add_argument("--sarif", action="store_true", help="Emit findings as SARIF 2.1.0")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors")
    args = parser.parse_args()

    scopes: set[str] | None = None
    if args.scope:
        requested = {s.strip().lower() for s in args.scope.split(",") if s.strip()}
        invalid = requested - set(VALID_SCOPES)
        if invalid:
            print(f"Error: Unknown --scope value(s): {', '.join(sorted(invalid))}. Valid: {', '.join(VALID_SCOPES)}", file=sys.stderr)
            return 2
        scopes = requested

    brief_contract: dict | None = None
    if args.brief:
        bp = Path(args.brief)
        if not bp.is_file():
            return usage_error(args, args.target or "", f"brief file {bp} not found.")
        brief_contract = load_brief_contract(bp)
    elif args.target and args.target != "-" and not args.check_palettes:
        found = find_project_brief(Path(args.target))
        if found:
            brief_contract = preference_contract(found)

    findings: list[Finding] = []
    target_label = ""
    files_scanned = 0

    if args.check_palettes:
        pal_path = Path(args.check_palettes).resolve()
        target_label = str(pal_path)
        files_scanned = 1
        findings.extend(check_palettes(pal_path))
    elif args.target == "-":
        raw = sys.stdin.read()
        ext = args.stdin_ext if args.stdin_ext.startswith(".") else f".{args.stdin_ext}"
        target_label = f"<stdin>{ext}"
        files_scanned = 1
        findings.extend(scan_text(raw, target_label, ext.lower(), args.mode, brief_contract=brief_contract, scopes=scopes))
    elif args.target:
        target = Path(args.target).resolve()
        target_label = str(target)
        if not target.exists():
            return usage_error(args, target_label, f"{target} does not exist.")
        files = collect_files(target)
        if not files:
            return usage_error(
                args,
                target_label,
                f"No supported source files found at {target} (supported: {', '.join(sorted(SOURCE_EXTS))}).",
            )
        files_scanned = len(files)
        for f in files:
            findings.extend(scan_file(f, target, args.mode, brief_contract=brief_contract, scopes=scopes))
    else:
        parser.error("Provide a target file/directory, '-' for stdin, or pass --check-palettes.")

    summary = compute_craft_score(findings, files_scanned=files_scanned)

    delta: dict | None = None
    if args.baseline:
        base_path = Path(args.baseline)
        if not base_path.is_file():
            print(f"Error: baseline file {base_path} not found.", file=sys.stderr)
            return 2
        try:
            prev = json.loads(read_text_any(base_path))
            delta = {
                "before_score": int(prev["score"]),
                "before_grade": str(prev.get("grade", "")),
                "score_diff": summary["score"] - int(prev["score"]),
                "errors_diff": summary["errors"] - int(prev.get("errors", 0)),
                "warnings_diff": summary["warnings"] - int(prev.get("warnings", 0)),
            }
        except (OSError, KeyError, ValueError) as exc:
            print(f"Error: invalid baseline JSON ({exc}).", file=sys.stderr)
            return 2

    if args.sarif:
        print(json.dumps(to_sarif(findings), indent=2))
    elif args.json:
        payload = {"target": target_label, **summary, "findings": [asdict(f) for f in findings]}
        if delta is not None:
            payload["delta"] = delta
        print(json.dumps(payload, indent=2))
    else:
        if not findings:
            print(
                f"Enamel audit clean: 0 findings across {files_scanned} file(s) · "
                f"Craft Score {summary['score']}/100 ({summary['grade']}) in {target_label}"
            )
        else:
            for f in findings:
                print(f"{f.file}:{f.line} [{f.rule}] ({f.severity}) {f.message}")
                print(f"    {f.snippet}")
                if f.fix:
                    print(f"    fix: {f.fix}")
            print(
                f"\nFound {len(findings)} Enamel finding(s) across {files_scanned} file(s) "
                f"({summary['errors']} error(s), {summary['warnings']} warning(s)) · "
                f"Craft Score {summary['score']}/100 ({summary['grade']})."
            )
        if delta is not None:
            sign = "+" if delta["score_diff"] >= 0 else ""
            print(
                f"Delta vs baseline: {delta['before_score']}/100 ({delta['before_grade']}) -> "
                f"{summary['score']}/100 ({summary['grade']}) "
                f"({sign}{delta['score_diff']} pts, errors {delta['errors_diff']:+d}, warnings {delta['warnings_diff']:+d})"
            )

    if args.strict:
        return 1 if findings else 0
    return 1 if any(f.severity == "error" for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
