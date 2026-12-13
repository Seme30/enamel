#!/usr/bin/env python3
"""Enamel UI & copy slop auditor.

Scans web and native app source files for common AI-generated UI patterns:
gradient headlines, chromatic glow shadows, fixed-width Tailwind box traps,
code-comment eyebrows, buzzword copy, and synthetic app chrome gradients.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SOURCE_EXTS = {
    ".css",
    ".scss",
    ".html",
    ".htm",
    ".tsx",
    ".jsx",
    ".ts",
    ".js",
    ".vue",
    ".svelte",
    ".kt",
    ".swift",
    ".dart",
}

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


@dataclass
class Finding:
    file: str
    line: int
    rule: str
    message: str
    snippet: str


RULES: list[tuple[str, re.Pattern[str], str, set[str] | None]] = [
    (
        "gradient-text",
        re.compile(r"(?:-webkit-)?background-clip\s*:\s*text|bg-clip-text", re.I),
        "Gradient headline text detected; use solid ink or a single anchor pigment.",
        {".css", ".scss", ".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"},
    ),
    (
        "tailwind-box-trap",
        re.compile(r"\bmax-w-(?:5|6|7)xl\b[^\"'`\n]*\bmx-auto\b|\bmx-auto\b[^\"'`\n]*\bmax-w-(?:5|6|7)xl\b"),
        "Fixed-width Tailwind box container detected; prefer fluid full-bleed bands on showcase pages.",
        {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"},
    ),
    (
        "code-eyebrow",
        re.compile(r">\s*//\s*[A-Z][A-Z0-9 _-]{2,}\s*<"),
        "Decorative '// EYEBROW' label detected; cut decorative metadata.",
        {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"},
    ),
    (
        "ai-buzzword-copy",
        re.compile(
            r"\b(?:effortlessly|supercharge|revolutioniz(?:e|ing)|next-generation|"
            r"streamline your workflow|unlock the power|seamless(?:ly)?\s+(?:experience|workflow|integration))\b",
            re.I,
        ),
        "Over-explained AI marketing phrase detected; name the action directly.",
        None,
    ),
    (
        "side-stripe-card",
        re.compile(r"border-left\s*:\s*[3-8]px\s+solid\b|\bborder-l-(?:4|8)\b"),
        "Thick colored side-stripe decoration detected; use clean surface separation instead.",
        {".css", ".scss", ".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"},
    ),
    (
        "native-gradient-chrome",
        re.compile(r"Brush\.(?:linear|horizontal|vertical|radial)Gradient\s*\(|LinearGradient\s*\("),
        "Synthetic gradient in native UI detected; verify it is real media/scrim and not decorative chrome.",
        {".kt", ".swift", ".dart"},
    ),
]

GLOW_SHADOW_RE = re.compile(
    r"box-shadow\s*:[^;\n]*0\s+0\s+(\d+)px[^;\n]*rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)",
    re.I,
)


def is_chromatic_glow(match: re.Match[str]) -> bool:
    blur = int(match.group(1))
    r, g, b = int(match.group(2)), int(match.group(3)), int(match.group(4))
    spread = max(r, g, b) - min(r, g, b)
    return blur >= 20 and spread >= 35


def scan_file(path: Path, root: Path) -> list[Finding]:
    ext = path.suffix.lower()
    if ext not in SOURCE_EXTS:
        return []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []

    rel = str(path.relative_to(root)) if path != root else path.name
    findings: list[Finding] = []
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        for rule_id, pattern, message, exts in RULES:
            if exts is not None and ext not in exts:
                continue
            if pattern.search(line):
                findings.append(Finding(rel, idx, rule_id, message, stripped[:120]))
        if ext in {".css", ".scss", ".html", ".htm", ".tsx", ".jsx"}:
            m = GLOW_SHADOW_RE.search(line)
            if m and is_chromatic_glow(m):
                findings.append(
                    Finding(
                        rel,
                        idx,
                        "glow-shadow",
                        "Chromatic glow box-shadow detected; use flat pigment or subtle neutral elevation.",
                        stripped[:120],
                    )
                )
    return findings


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
    parser = argparse.ArgumentParser(description="Audit source files against Enamel rules.")
    parser.add_argument("target", help="File or directory to audit")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON")
    parser.add_argument("--warn-only", action="store_true", help="Always exit 0")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Error: path not found: {target}", file=sys.stderr)
        return 2

    root = target.parent if target.is_file() else target
    findings: list[Finding] = []
    for f in collect_files(target):
        findings.extend(scan_file(f, root))

    if args.json:
        print(json.dumps({"count": len(findings), "findings": [asdict(x) for x in findings]}, indent=2))
    elif not findings:
        print(f"Enamel audit clean: 0 findings in {target}")
    else:
        for item in findings:
            print(f"{item.file}:{item.line} [{item.rule}] {item.message}")
            print(f"    {item.snippet}")
        print(f"\nFound {len(findings)} Enamel finding(s).")

    if findings and not args.warn_only:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
