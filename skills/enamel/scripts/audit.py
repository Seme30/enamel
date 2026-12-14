#!/usr/bin/env python3
"""Enamel precision anti-AI-slop auditor & Craft Score engine (zero dependencies).

Targets real AI-generated UI smells without blocking sculptural lighting,
porcelain radial sheen, rich mineral pigments, or intentional editorial prose:
  - Gradient headline text & synthetic purple/cyan/pink neon gradients (CSS + Tailwind v3/v4)
  - High-opacity chromatic laser glow shadows (rgba + CSS Color 4 space-separated rgb)
  - Lightness + Chroma + Hue aware OKLCH electric neon detector
  - WCAG 2.1 AA contrast & OKLCH validation on data/palettes.json (--check-palettes)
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
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

WEB_EXTS = {".css", ".scss", ".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"}
NATIVE_EXTS = {".kt", ".swift", ".dart"}
SOURCE_EXTS = WEB_EXTS | NATIVE_EXTS | {".ts", ".js"}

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


# ── Pure-Python sRGB -> OKLCH & WCAG 2.1 Math ─────────────────────────────────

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
        re.compile(r"(?:-webkit-)?background-clip\s*:\s*text|\bbg-clip-text\b", re.I),
        "Gradient headline text detected; use crisp ink or a single anchor pigment.",
        "Remove background-clip: text and set color: var(--enamel-ink) or var(--enamel-anchor).",
    ),
    (
        "synthetic-neon-gradient",
        "error",
        re.compile(
            r"\bbg-(?:gradient|linear)-to-[trbl]{1,2}\b[^\"'`\n]*\b(?:from|via|to)-(?:indigo|purple|violet|fuchsia|cyan|pink)-\d{2,3}\b|"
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
        re.compile(r"\btransition\s*:\s*all\b|\btransition-all\b", re.I),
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
            r"--(?:enamel-)?font-(?:display|heading|title)\s*:[^;\n]*\b(?:Inter|Roboto|Poppins|Open Sans|Arial)\b|"
            r"\bfont-\[['\"]?(?:Inter|Roboto|Poppins|Arial)['\"]?\]",
            re.I,
        ),
        "Generic Inter/Roboto/Poppins/Arial display font detected; choose an expressive material voice.",
        "Pick a curated non-slop pairing from data/typography.json or run scripts/brief.py.",
    ),
    (
        "harsh-void-black",
        "warning",
        re.compile(
            r"background(?:-color)?\s*:(?![^;\n]*rgba?\()[^;\n]*(?:#000(?:000)?\b|\bblack\b)|"
            r"--[\w-]*(?:ground|bg|background|canvas|surface)\s*:\s*#000(?:000)?\b|"
            r"\bbg-black\b|\bbg-\[#000(?:000)?\]",
            re.I,
        ),
        "Pure #000000 web canvas reads harsh and synthetic; use warm kiln charcoal or mineral night.",
        "Replace #000000 with warm charcoal (#151412 / #1A1411) or mineral night (#0E121D / #0A181D).",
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
            r"streamline your workflow|unlock the power|elevate your|"
            r"seamless(?:ly)?\s+(?:experience|workflow|integration))\b",
            re.I,
        ),
        "Over-explained AI marketing phrase detected; name the thing plainly.",
        "Delete hype verbs and state the concrete human object, craft, or action.",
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
]

# Matches rgba(r, g, b, a) AND CSS Color 4 rgb(r g b / a)
GLOW_SHADOW_RE = re.compile(
    r"box-shadow\s*:[^;\n]*0\s+0\s+(\d+)px[^;\n]*rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*(?:,|/)\s*([0-9.]+%?)\s*\)",
    re.I,
)
CLASS_ATTR_RE = re.compile(r"""\bclass(?:Name)?\s*=\s*(?:"([^"]+)"|'([^']+)')""")
UTILITY_TOKEN_RE = re.compile(
    r"^(?:[a-z]+:)*(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|w|h|min-w|max-w|min-h|max-h|flex|grid|gap|bg|text|border|rounded|shadow|items|justify|space|tracking|leading|font)-"
)
COLOR_HEX_RE = re.compile(r"(?:#([0-9a-fA-F]{6})\b|0x[fF]{2}([0-9a-fA-F]{6})\b)")
CSS_OUTLINE_NONE_RE = re.compile(r"\boutline\s*:\s*(?:none|0)\b", re.I)
KEYFRAMES_RE = re.compile(r"@keyframes\b")
TRANSITION_DECL_RE = re.compile(r"\btransition\s*:")
DISPLAY_SELECTOR_RE = re.compile(r"(?:^|[\s,])(?:h1|h2|\.(?:hero|display|title|headline)[\w-]*)\b[^\{]*\{", re.I)
SLOP_FONT_FAMILY_RE = re.compile(r"font-family\s*:[^;\n]*\b(?:Inter|Roboto|Poppins|Open Sans|Arial)\b", re.I)
COMPONENT_MOTION_RE = re.compile(r"<motion\.|\banimate-(?:bounce|pulse|spin|ping)\b")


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


def scan_file(path: Path, root: Path, mode: str) -> list[Finding]:
    ext = path.suffix.lower()
    if ext not in SOURCE_EXTS:
        return []
    try:
        full_text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    lines = full_text.splitlines()

    rel = str(path.relative_to(root)) if path != root else path.name
    findings: list[Finding] = []

    run_web = mode == "web" or (mode == "auto" and ext in WEB_EXTS)
    run_native = mode == "native" or (mode == "auto" and ext in NATIVE_EXTS)

    has_reduced_motion = bool(re.search(r"prefers-reduced-motion|useReducedMotion|motion-reduce:|reducedMotion", full_text))
    has_file_ignore_rm = "enamel-ignore: reduced-motion" in full_text
    keyframes_count = 0
    transition_count = 0
    component_motion_count = 0
    in_display_block = False
    skip_next = False

    for idx0, line in enumerate(lines):
        idx = idx0 + 1
        stripped = line.strip()
        if not stripped:
            continue
        if "enamel-ignore-next-line" in line:
            skip_next = True
            continue
        if skip_next:
            skip_next = False
            continue
        if "enamel-ignore" in line:
            continue
        # Skip pure single-line comments (/* ... */, // ..., <!-- ... -->) so explanatory notes never false-positive
        if (
            (stripped.startswith("/*") and stripped.endswith("*/"))
            or stripped.startswith("//")
            or (stripped.startswith("<!--") and stripped.endswith("-->"))
        ):
            continue

        for rule_id, sev, pattern, message, fix in COPY_RULES:
            if pattern.search(line):
                findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120], fix))

        if run_web:
            if KEYFRAMES_RE.search(line):
                keyframes_count += 1
            transition_count += len(TRANSITION_DECL_RE.findall(line))
            if COMPONENT_MOTION_RE.search(line):
                component_motion_count += 1

            # Lightweight active-selector tracking for heading/display font-family checks
            if DISPLAY_SELECTOR_RE.search(line):
                in_display_block = True
            if in_display_block and SLOP_FONT_FAMILY_RE.search(line):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "slop-display-font",
                        "warning",
                        "Generic Inter/Roboto/Poppins/Arial display font detected on heading selector.",
                        stripped[:120],
                        "Pick a curated non-slop pairing from data/typography.json or run scripts/brief.py.",
                    )
                )
            if in_display_block and "}" in line:
                in_display_block = False

            for rule_id, sev, pattern, message, fix in WEB_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120], fix))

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

            for cm in CLASS_ATTR_RE.finditer(line):
                cls_val = cm.group(1) or cm.group(2) or ""
                tokens = cls_val.split()
                if "outline-none" in tokens and not any(t.startswith("focus-visible:") for t in tokens):
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "outline-none-unsafe",
                            "error",
                            "Tailwind 'outline-none' used without a paired 'focus-visible:' indicator on the same element.",
                            stripped[:120],
                            "Pair outline-none with focus-visible:outline-2 focus-visible:outline-offset-2.",
                        )
                    )
                util_tokens = [t for t in tokens if UTILITY_TOKEN_RE.match(t)]
                if len(util_tokens) >= 10:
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

        if run_native:
            for rule_id, sev, pattern, message, fix in NATIVE_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120], fix))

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
        findings.extend(scan_html_link_integrity(path, lines, rel))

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
                        f"Adjust {label} lightness until WCAG 2.1 contrast reaches >= {minimum}:1.",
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit source files and pigment studies against Enamel rules.")
    parser.add_argument("target", nargs="?", help="File or directory to audit")
    parser.add_argument("--mode", default="auto", choices=("auto", "web", "native"), help="Audit mode")
    parser.add_argument("--check-palettes", nargs="?", const=str(DEFAULT_PALETTES), help="Validate palettes.json WCAG & OKLCH")
    parser.add_argument("--baseline", metavar="JSON_PATH", help="Compare against a previous --json audit snapshot to show Craft Score delta")
    parser.add_argument("--json", action="store_true", help="Emit findings and Craft Score as JSON")
    parser.add_argument("--sarif", action="store_true", help="Emit findings as SARIF 2.1.0")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors")
    args = parser.parse_args()

    findings: list[Finding] = []
    target_label = ""
    files_scanned = 0

    if args.check_palettes:
        pal_path = Path(args.check_palettes).resolve()
        target_label = str(pal_path)
        files_scanned = 1
        findings.extend(check_palettes(pal_path))
    elif args.target:
        target = Path(args.target).resolve()
        target_label = str(target)
        if not target.exists():
            print(f"Error: {target} does not exist.", file=sys.stderr)
            return 2
        files = collect_files(target)
        if not files:
            print(
                f"Error: No supported source files found at {target} "
                f"(supported: {', '.join(sorted(SOURCE_EXTS))}).",
                file=sys.stderr,
            )
            return 2
        files_scanned = len(files)
        for f in files:
            findings.extend(scan_file(f, target, args.mode))
    else:
        parser.error("Provide a target file/directory or pass --check-palettes.")

    summary = compute_craft_score(findings, files_scanned=files_scanned)

    delta: dict | None = None
    if args.baseline:
        base_path = Path(args.baseline)
        if not base_path.is_file():
            print(f"Error: baseline file {base_path} not found.", file=sys.stderr)
            return 2
        try:
            prev = json.loads(base_path.read_text(encoding="utf-8"))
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
