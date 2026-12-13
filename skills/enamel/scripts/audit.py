#!/usr/bin/env python3
"""Enamel design & copy slop auditor (zero external dependencies).

Checks web and native mobile source files against Enamel rules:
  - Pure-Python OKLCH chroma / synthetic neon guard
  - Pure-Python WCAG 2.1 contrast verification (--check-palettes)
  - Gradient headlines, chromatic glow shadows, thick side-stripes
  - Fixed-width Tailwind box traps & utility-class walls
  - Code-comment eyebrows, ALL-CAPS pills, AI buzzwords, compound names, subtitle bloat
  - Native Compose / SwiftUI / Flutter / React Native gradient & glow chrome

Supports --mode (auto|web|app), --json, --sarif, --warn-only, and --check-palettes.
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
APP_EXTS = {".kt", ".swift", ".dart"}
SOURCE_EXTS = WEB_EXTS | APP_EXTS | {".ts", ".js"}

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


def is_synthetic_neon(hex_color: str) -> tuple[bool, float, float]:
    rgb = parse_hex(hex_color)
    if rgb is None:
        return False, 0.0, 0.0
    _, chroma, hue = rgb_to_oklch(*rgb)
    if chroma > 0.235:
        return True, chroma, hue
    # Electric cyan / purple / magenta AI-slop band
    if 185.0 <= hue <= 325.0 and chroma > 0.165:
        return True, chroma, hue
    return False, chroma, hue


# ── Regex & Heuristic Rules ───────────────────────────────────────────────────

WEB_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "gradient-text",
        "error",
        re.compile(r"(?:-webkit-)?background-clip\s*:\s*text|\bbg-clip-text\b", re.I),
        "Gradient headline text detected; use solid ink or a single anchor pigment.",
    ),
    (
        "tailwind-box-trap",
        "error",
        re.compile(r"\bmax-w-(?:5|6|7)xl\b[^\"'`\n]*\bmx-auto\b|\bmx-auto\b[^\"'`\n]*\bmax-w-(?:5|6|7)xl\b"),
        "Fixed-width Tailwind box container detected; prefer fluid full-bleed bands on showcase pages.",
    ),
    (
        "tailwind-gradient-slop",
        "error",
        re.compile(r"\bbg-gradient-to-[trbl]{1,2}\b[^\"'`\n]*\b(?:from|via|to)-(?:indigo|purple|violet|fuchsia|cyan|pink)-\d{2,3}\b"),
        "Synthetic SaaS Tailwind gradient detected; use flat physical enamel pigment.",
    ),
    (
        "tailwind-arbitrary-glow",
        "error",
        re.compile(r"\bshadow-\[0_0_(?:2\d|[3-9]\d|\d{3,})px"),
        "Tailwind arbitrary glow shadow detected; use flat pigment or subtle neutral elevation.",
    ),
    (
        "side-stripe-card",
        "warning",
        re.compile(r"border-left\s*:\s*[3-8]px\s+solid\b|\bborder-l-(?:4|8)\b"),
        "Thick colored side-stripe decoration detected; use clean surface separation instead.",
    ),
    (
        "code-eyebrow",
        "error",
        re.compile(r">\s*//\s*[A-Z][A-Z0-9 _-]{2,}\s*<"),
        "Decorative '// EYEBROW' label detected; cut decorative metadata.",
    ),
    (
        "all-caps-pill",
        "warning",
        re.compile(r">\s*(?:AI-POWERED|NEXT-GEN|ZERO CLOUD|100% SEAMLESS|BUILT FOR THE FUTURE)[^<]{0,40}<"),
        "ALL-CAPS hype badge detected; state one concrete fact plainly or remove it.",
    ),
]

APP_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "native-gradient-chrome",
        "warning",
        re.compile(r"Brush\.(?:linear|horizontal|vertical|radial)Gradient\s*\(|(?:Linear|Radial)Gradient\s*\("),
        "Synthetic gradient in native UI detected; verify it is real media/scrim and not decorative chrome.",
    ),
    (
        "native-glow-shadow",
        "warning",
        re.compile(
            r"ambientColor\s*=|spotColor\s*=|\.shadow\([^)\n]*color\s*:[^)\n]*radius\s*:\s*(?:1[6-9]|[2-9]\d)|"
            r"BoxShadow\([^)\n]*blurRadius\s*:\s*(?:[2-9]\d)|shadowRadius\s*:\s*(?:1[6-9]|[2-9]\d)"
        ),
        "Large or tinted native glow shadow detected; prefer 1dp hairline borders or subtle neutral elevation.",
    ),
    (
        "native-pure-black",
        "warning",
        re.compile(r"(?:background|scaffoldBackgroundColor|containerColor)\s*[=:]\s*(?:Color\.Black|Color\.black|Color\(0xFF000000\))"),
        "Pure #000000 app canvas detected; prefer warm charcoal (#12151C / #161514) for dark mode.",
    ),
    (
        "native-glass-abuse",
        "warning",
        re.compile(r"\.ultraThinMaterial\b"),
        "Unprompted glassmorphism (.ultraThinMaterial) detected; use solid paper/ink surfaces for utility cards.",
    ),
]

SHARED_COPY_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "ai-buzzword-copy",
        "error",
        re.compile(
            r"\b(?:effortlessly|supercharge|revolutioniz(?:e|ing)|next-generation|"
            r"streamline your workflow|unlock the power|elevate your|"
            r"seamless(?:ly)?\s+(?:experience|workflow|integration))\b",
            re.I,
        ),
        "Over-explained AI marketing phrase detected; name the action directly.",
    ),
    (
        "fake-telemetry",
        "warning",
        re.compile(r"\b(?:99\.9%\s+accuracy|10x\s+faster|100x\s+faster)\b", re.I),
        "Generic marketing metric detected; replace with a real concrete proof point or remove.",
    ),
    (
        "ai-compound-name",
        "warning",
        re.compile(
            r"\b(?:Sunlit|Lumina|Aura|Nexus|Velvet|Nova|Quantum|Hyper|Omni|Synth)"
            r"(?:Craft|Flow|UI|Kit|Studio|Grid|Pulse|Mind|Surface|Sync|Hub)\b"
        ),
        "Two-word AI compound name detected; prefer a single concrete pre-AI noun.",
    ),
]

GLOW_SHADOW_RE = re.compile(
    r"box-shadow\s*:[^;\n]*0\s+0\s+(\d+)px[^;\n]*rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)",
    re.I,
)
CLASS_ATTR_RE = re.compile(r"""\bclass(?:Name)?\s*=\s*["']([^"']+)["']""")
COLOR_HEX_RE = re.compile(r"(?:#([0-9a-fA-F]{6})\b|0x[fF]{2}([0-9a-fA-F]{6})\b)")
LONG_CARD_P_RE = re.compile(r"<p(?:\s[^>]*)?>([^<]{110,})</p>", re.I | re.S)


def is_chromatic_glow(match: re.Match[str]) -> bool:
    blur = int(match.group(1))
    r, g, b = int(match.group(2)), int(match.group(3)), int(match.group(4))
    return blur >= 20 and (max(r, g, b) - min(r, g, b)) >= 35


def scan_file(path: Path, root: Path, mode: str) -> list[Finding]:
    ext = path.suffix.lower()
    if ext not in SOURCE_EXTS:
        return []
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []

    rel = str(path.relative_to(root)) if path != root else path.name
    lines = content.splitlines()
    findings: list[Finding] = []

    run_web = mode == "web" or (mode == "auto" and ext in WEB_EXTS)
    run_app = mode == "app" or (mode == "auto" and (ext in APP_EXTS or ext in {".ts", ".tsx"}))

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue

        for rule_id, sev, pattern, message in SHARED_COPY_RULES:
            if pattern.search(line):
                findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120]))

        if run_web:
            for rule_id, sev, pattern, message in WEB_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120]))

            m = GLOW_SHADOW_RE.search(line)
            if m and is_chromatic_glow(m):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "glow-shadow",
                        "error",
                        "Chromatic glow box-shadow detected; use flat pigment or subtle neutral elevation.",
                        stripped[:120],
                    )
                )

            for cm in CLASS_ATTR_RE.finditer(line):
                tokens = [t for t in cm.group(1).split() if t]
                if len(tokens) > 8:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "tailwind-utility-wall",
                            "warning",
                            f"Element carries {len(tokens)} utility classes; extract a semantic CSS class.",
                            stripped[:120],
                        )
                    )

        if run_app:
            for rule_id, sev, pattern, message in APP_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120]))

        # OKLCH synthetic neon check on declared hex colors
        for hm in COLOR_HEX_RE.finditer(line):
            hex6 = hm.group(1) or hm.group(2)
            flagged, chroma, hue = is_synthetic_neon(f"#{hex6}")
            if flagged:
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "oklch-neon",
                        "warning",
                        f"Color #{hex6.upper()} fails Enamel Paint-Tube ceiling (OKLCH C={chroma:.3f}, H={hue:.0f}°); shift toward matte daylight pigment.",
                        stripped[:120],
                    )
                )

    # Multi-line subtitle bloat check on HTML/JSX
    if run_web and ext in {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"}:
        for pm in LONG_CARD_P_RE.finditer(content):
            words = pm.group(1).split()
            if len(words) > 20:
                line_no = content.count("\n", 0, pm.start()) + 1
                findings.append(
                    Finding(
                        rel,
                        line_no,
                        "subtitle-bloat",
                        "warning",
                        f"Paragraph has {len(words)} words (Enamel showcase limit <= 20); trim or show the real UI instead.",
                        " ".join(words)[:120],
                    )
                )

    return findings


def check_palettes(palettes_path: Path) -> list[Finding]:
    data = json.loads(palettes_path.read_text(encoding="utf-8"))
    findings: list[Finding] = []
    rel = palettes_path.name

    for key, p in data.get("palettes", {}).items():
        sc = p["showcase"]
        # Check showcase OKLCH chroma ceilings
        all_sc_colors = {
            "ground": sc["ground"],
            "paper": sc["paper"],
            "hero": sc["hero"],
            "ink": sc["ink"],
            "muted": sc["muted"],
            "anchor": sc["anchor"],
            **sc["pigments"],
        }
        for cname, chex in all_sc_colors.items():
            flagged, chroma, hue = is_synthetic_neon(chex)
            if flagged:
                findings.append(
                    Finding(
                        rel,
                        1,
                        "palette-oklch",
                        "error",
                        f"{key}.showcase.{cname} ({chex}) exceeds OKLCH ceiling (C={chroma:.3f}, H={hue:.0f}°).",
                        f"{key}.{cname}={chex}",
                    )
                )

        # Showcase WCAG AA checks
        sc_pairs = [
            ("ink on ground", sc["ink"], sc["ground"], 4.5),
            ("ink on paper", sc["ink"], sc["paper"], 4.5),
            ("ink on hero", sc["ink"], sc["hero"], 4.5),
            ("muted on ground", sc["muted"], sc["ground"], 4.5),
            ("onAnchor on anchor", sc["onAnchor"], sc["anchor"], 4.5),
        ]
        # On light showcase schemes, ink sits directly on every pigment vessel.
        # On dark showcase schemes, onAnchor (dark ink) sits on filled pigment chips.
        pigment_text = sc["ink"] if sc["scheme"] == "light" else sc["onAnchor"]
        for pname, phex in sc["pigments"].items():
            sc_pairs.append((f"text on pigment.{pname}", pigment_text, phex, 4.5))

        for label, fg, bg, minimum in sc_pairs:
            ratio = contrast_ratio(fg, bg)
            if ratio < minimum:
                findings.append(
                    Finding(
                        rel,
                        1,
                        "palette-wcag",
                        "error",
                        f"{key}.showcase {label} ({fg} on {bg}) contrast {ratio:.2f}:1 < {minimum}:1.",
                        f"{key}: {fg} / {bg}",
                    )
                )

        # Utility light & dark checks
        for variant in ("light", "dark"):
            u = p["utility"][variant]
            for cname, chex in u.items():
                flagged, chroma, hue = is_synthetic_neon(chex)
                if flagged:
                    findings.append(
                        Finding(
                            rel,
                            1,
                            "palette-oklch",
                            "error",
                            f"{key}.utility.{variant}.{cname} ({chex}) exceeds OKLCH ceiling (C={chroma:.3f}, H={hue:.0f}°).",
                            f"{key}.{variant}.{cname}={chex}",
                        )
                    )
            u_pairs = [
                ("ink on canvas", u["ink"], u["canvas"], 4.5),
                ("ink on surface", u["ink"], u["surface"], 4.5),
                ("muted on canvas", u["muted"], u["canvas"], 4.5),
                ("muted on surface", u["muted"], u["surface"], 4.5),
                ("onPrimary on primary", u["onPrimary"], u["primary"], 4.5),
                ("onAccent on accent", u["onAccent"], u["accent"], 4.5),
                ("onError on error", u["onError"], u["error"], 4.5),
            ]
            for label, fg, bg, minimum in u_pairs:
                ratio = contrast_ratio(fg, bg)
                if ratio < minimum:
                    findings.append(
                        Finding(
                            rel,
                            1,
                            "palette-wcag",
                            "error",
                            f"{key}.utility.{variant} {label} ({fg} on {bg}) contrast {ratio:.2f}:1 < {minimum}:1.",
                            f"{key}.{variant}: {fg} / {bg}",
                        )
                    )
    return findings


def to_sarif(findings: list[Finding]) -> dict:
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "Enamel Audit",
                        "informationUri": "https://github.com/arkias/enamel",
                    }
                },
                "results": [
                    {
                        "ruleId": f.rule,
                        "level": "error" if f.severity == "error" else "warning",
                        "message": {"text": f.message},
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
        return [target]
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(target):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix.lower() in SOURCE_EXTS:
                files.append(p)
    return sorted(files)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit source files and palettes against Enamel rules.")
    parser.add_argument("target", nargs="?", help="File or directory to audit")
    parser.add_argument("--mode", default="auto", choices=("auto", "web", "app"), help="Audit mode")
    parser.add_argument("--check-palettes", nargs="?", const=str(DEFAULT_PALETTES), help="Validate palettes.json WCAG & OKLCH")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON")
    parser.add_argument("--sarif", action="store_true", help="Emit findings as SARIF 2.1.0")
    parser.add_argument("--warn-only", action="store_true", help="Always exit 0")
    args = parser.parse_args()

    findings: list[Finding] = []
    label = ""

    if args.check_palettes:
        p_path = Path(args.check_palettes).resolve()
        findings.extend(check_palettes(p_path))
        label = str(p_path)

    if args.target:
        target = Path(args.target).resolve()
        if not target.exists():
            print(f"Error: path not found: {target}", file=sys.stderr)
            return 2
        root = target.parent if target.is_file() else target
        for f in collect_files(target):
            findings.extend(scan_file(f, root, args.mode))
        label = str(target)

    if not args.check_palettes and not args.target:
        parser.error("Provide a target path or --check-palettes")

    if args.sarif:
        print(json.dumps(to_sarif(findings), indent=2))
    elif args.json:
        print(json.dumps({"count": len(findings), "findings": [asdict(x) for x in findings]}, indent=2))
    elif not findings:
        print(f"Enamel audit clean: 0 findings in {label}")
    else:
        for item in findings:
            print(f"{item.file}:{item.line} [{item.rule}] ({item.severity}) {item.message}")
            print(f"    {item.snippet}")
        print(f"\nFound {len(findings)} Enamel finding(s).")

    if findings and not args.warn_only:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
