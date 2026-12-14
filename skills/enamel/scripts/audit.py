#!/usr/bin/env python3
"""Enamel precision anti-AI-slop auditor (zero external dependencies).

Targets real AI-generated UI smells without blocking sculptural lighting,
porcelain radial sheen, rich mineral pigments, or intentional editorial prose:
  - Gradient headline text & synthetic purple/cyan/pink neon gradients
  - High-opacity chromatic laser glow shadows (soft warm ambient bounce passes)
  - Lightness + Chroma + Hue aware OKLCH electric neon detector
  - WCAG 2.1 AA contrast validation on data/palettes.json (--check-palettes)
  - Decorative '// EYEBROW' labels, hype pills, fake telemetry, AI buzzwords & compound names
  - Optional native platform checks (--mode native)
  - Inline 'enamel-ignore' suppression comment support

Exit codes:
  0 — No errors (warnings do not fail unless --strict is passed)
  1 — One or more errors (or warnings under --strict)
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
    # Pure electric neon across any hue (very bright + extreme chroma)
    if L > 0.62 and C > 0.265:
        return True, L, C, H
    # Electric cyan / violet / magenta SaaS neon band (bright/mid-bright + high chroma)
    if 185.0 <= H <= 335.0 and L > 0.56 and C > 0.195:
        return True, L, C, H
    return False, L, C, H


# ── Rules ─────────────────────────────────────────────────────────────────────

WEB_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "gradient-text",
        "error",
        re.compile(r"(?:-webkit-)?background-clip\s*:\s*text|\bbg-clip-text\b", re.I),
        "Gradient headline text detected; use crisp ink or a single anchor pigment.",
    ),
    (
        "synthetic-neon-gradient",
        "error",
        re.compile(
            r"\bbg-gradient-to-[trbl]{1,2}\b[^\"'`\n]*\b(?:from|via|to)-(?:indigo|purple|violet|fuchsia|cyan|pink)-\d{2,3}\b|"
            r"linear-gradient\([^)\n]*(?:#(?:6366f1|8b5cf6|a855f7|06b6d4|22d3ee|ec4899|00f0ff|ff00ff))",
            re.I,
        ),
        "Synthetic neon SaaS gradient detected; prefer natural daylight pigment or subtle porcelain optical sheen.",
    ),
    (
        "tailwind-arbitrary-glow",
        "error",
        re.compile(r"\bshadow-\[0_0_(?:2\d|[3-9]\d|\d{3,})px"),
        "Arbitrary glow shadow detected; use layered warm contact/ambient shadows instead.",
    ),
    (
        "code-eyebrow",
        "error",
        re.compile(r">\s*//\s*[A-Z][A-Z0-9 _-]{2,}\s*<"),
        "Decorative '// EYEBROW' label detected; cut decorative metadata.",
    ),
    (
        "hype-pill",
        "warning",
        re.compile(r">\s*(?:AI-POWERED|NEXT-GEN|ZERO CLOUD|100% SEAMLESS|BUILT FOR THE FUTURE)[^<]{0,40}<"),
        "ALL-CAPS hype badge detected; state one concrete fact plainly or remove it.",
    ),
]

NATIVE_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "native-pure-black-canvas",
        "warning",
        re.compile(r"(?:scaffoldBackgroundColor|containerColor)\s*[=:]\s*(?:Color\.Black|Color\(0xFF000000\))"),
        "Pure #000000 app canvas detected; consider warm charcoal (#151412 / #171513) for dark mode.",
    ),
    (
        "native-neon-shadow",
        "warning",
        re.compile(r"(?:ambientColor|spotColor)\s*=\s*Color\(0xFF(?:6366|8B5C|00F0|FF00|EC48)", re.I),
        "Neon tinted native shadow detected; prefer subtle neutral or warm-tinted depth.",
    ),
]

COPY_RULES: list[tuple[str, str, re.Pattern[str], str]] = [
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
    ),
    (
        "fake-telemetry",
        "warning",
        re.compile(r"\b(?:99\.9%\s+accuracy|10x\s+faster|100x\s+faster)\b", re.I),
        "Generic marketing metric detected; replace with a real concrete detail or remove.",
    ),
    (
        "ai-compound-name",
        "warning",
        re.compile(
            r"\b(?:Sunlit|Lumina|Aura|Nexus|Velvet|Nova|Quantum|Hyper|Omni|Synth)"
            r"(?:Craft|Flow|UI|Kit|Studio|Grid|Pulse|Mind|Surface|Sync|Hub)\b"
        ),
        "Two-word AI compound name detected; prefer a single grounded pre-AI noun.",
    ),
]

GLOW_SHADOW_RE = re.compile(
    r"box-shadow\s*:[^;\n]*0\s+0\s+(\d+)px[^;\n]*rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([0-9.]+)\s*\)",
    re.I,
)
CLASS_ATTR_RE = re.compile(r"""\bclass(?:Name)?\s*=\s*["']([^"']+)["']""")
UTILITY_TOKEN_RE = re.compile(
    r"^(?:[a-z]+:)*(?:p|px|py|pt|pb|pl|pr|m|mx|my|mt|mb|ml|mr|w|h|min-w|max-w|min-h|max-h|flex|grid|gap|bg|text|border|rounded|shadow|items|justify|space|tracking|leading|font)-"
)
COLOR_HEX_RE = re.compile(r"(?:#([0-9a-fA-F]{6})\b|0x[fF]{2}([0-9a-fA-F]{6})\b)")


def is_laser_glow(match: re.Match[str]) -> bool:
    blur = int(match.group(1))
    r, g, b = int(match.group(2)), int(match.group(3)), int(match.group(4))
    alpha = float(match.group(5))
    return blur >= 20 and alpha >= 0.20 and (max(r, g, b) - min(r, g, b)) >= 45


def scan_file(path: Path, root: Path, mode: str) -> list[Finding]:
    ext = path.suffix.lower()
    if ext not in SOURCE_EXTS:
        return []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []

    rel = str(path.relative_to(root)) if path != root else path.name
    findings: list[Finding] = []

    run_web = mode == "web" or (mode == "auto" and ext in WEB_EXTS)
    run_native = mode == "native" or (mode == "auto" and ext in NATIVE_EXTS)

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or "enamel-ignore" in line:
            continue

        for rule_id, sev, pattern, message in COPY_RULES:
            if pattern.search(line):
                findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120]))

        if run_web:
            for rule_id, sev, pattern, message in WEB_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120]))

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
                    )
                )

            for cm in CLASS_ATTR_RE.finditer(line):
                util_tokens = [t for t in cm.group(1).split() if UTILITY_TOKEN_RE.match(t)]
                if len(util_tokens) >= 10:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "tailwind-utility-wall",
                            "warning",
                            f"Element carries {len(util_tokens)} Tailwind utility classes; consider handwritten semantic CSS.",
                            stripped[:120],
                        )
                    )

        if run_native:
            for rule_id, sev, pattern, message in NATIVE_RULES:
                if pattern.search(line):
                    findings.append(Finding(rel, idx, rule_id, sev, message, stripped[:120]))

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
                    )
                )

    return findings


def check_palettes(palettes_path: Path) -> list[Finding]:
    data = json.loads(palettes_path.read_text(encoding="utf-8"))
    findings: list[Finding] = []
    rel = palettes_path.name

    for key, p in data.get("palettes", {}).items():
        colors = {
            "ground": p["ground"],
            "paper": p["paper"],
            "ink": p["ink"],
            "muted": p["muted"],
            "anchor": p["anchor"],
            "accent": p["accent"],
            **p["pigments"],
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
                    )
                )

        pairs = [
            ("ink on ground", p["ink"], p["ground"], 4.5),
            ("ink on paper", p["ink"], p["paper"], 4.5),
            ("muted on ground", p["muted"], p["ground"], 4.5),
            ("muted on paper", p["muted"], p["paper"], 4.5),
            ("onAnchor on anchor", p["onAnchor"], p["anchor"], 4.5),
            ("onAccent on accent", p["onAccent"], p["accent"], 4.5),
        ]
        pigment_text = p["ink"] if p["scheme"] == "light" else p["onAnchor"]
        for pname, phex in p["pigments"].items():
            pairs.append((f"text on pigment.{pname}", pigment_text, phex, 4.5))

        d = p["dark"]
        pairs += [
            ("dark.ink on dark.ground", d["ink"], d["ground"], 4.5),
            ("dark.ink on dark.paper", d["ink"], d["paper"], 4.5),
            ("dark.muted on dark.ground", d["muted"], d["ground"], 4.5),
            ("dark.muted on dark.paper", d["muted"], d["paper"], 4.5),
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
    parser = argparse.ArgumentParser(description="Audit source files and pigment studies against Enamel rules.")
    parser.add_argument("target", nargs="?", help="File or directory to audit")
    parser.add_argument("--mode", default="auto", choices=("auto", "web", "native"), help="Audit mode")
    parser.add_argument("--check-palettes", nargs="?", const=str(DEFAULT_PALETTES), help="Validate palettes.json WCAG & OKLCH")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON")
    parser.add_argument("--sarif", action="store_true", help="Emit findings as SARIF 2.1.0")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors")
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

    if args.warn_only:
        return 0
    has_fail = any(f.severity == "error" for f in findings) or (args.strict and bool(findings))
    return 1 if has_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
