#!/usr/bin/env python3
"""Optional Enamel platform token & DESIGN.md compiler (zero dependencies).

Defaults to generating unified CSS (color + typography + material motion/optics)
and DESIGN.md. Pass explicit --targets to export native platform schemes
(compose, swiftui, flutter, rn), or --from-brief ./ENAMEL.md to sync directly
from persistent project design memory.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PALETTES_PATH = DATA_DIR / "palettes.json"
TYPOGRAPHY_PATH = DATA_DIR / "typography.json"
ALL_TARGETS = ("css", "design-md", "compose", "swiftui", "flutter", "rn")
DEFAULT_TARGETS = ["css", "design-md"]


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


def load_data() -> tuple[dict, dict, dict]:
    pal_doc = json.loads(PALETTES_PATH.read_text(encoding="utf-8"))
    typo_doc = json.loads(TYPOGRAPHY_PATH.read_text(encoding="utf-8"))
    return pal_doc["palettes"], pal_doc["material_optics"], typo_doc["pairings"]


def parse_enamel_brief(path: Path) -> dict[str, str]:
    meta = parse_meta(read_text_any(path)) or {}
    keys = ("palette", "typography", "navigation", "motion")
    if not all(k in meta for k in keys):
        raise ValueError(f"{path} does not contain a valid `enamel-meta:` header line.")
    return {k: meta[k] for k in keys}


def hex_to_0x(color: str) -> str:
    return f"0xFF{color.lstrip('#').upper()}"


def hex_to_swift(color: str) -> str:
    return f"0x{color.lstrip('#').upper()}"


def pascal(name: str) -> str:
    return "".join(part.capitalize() for part in name.replace("_", "-").split("-"))


def compile_css(key: str, p: dict, typo_key: str, t: dict, m: dict) -> str:
    d = p["dark"]
    scheme_decl = "light dark" if p["scheme"] == "light" else "dark"
    lines = [
        f"/* Enamel Unified Tokens — Palette: {p['name']} ({key}) · Type: {t['name']} ({typo_key}) · Material: {m['material']} */",
        ":root {",
        f"  color-scheme: {scheme_decl};",
        f"  --enamel-ground: {p['ground']};",
        f"  --enamel-paper: {p['paper']};",
        f"  --enamel-ink: {p['ink']};",
        f"  --enamel-muted: {p['muted']};",
        f"  --enamel-hairline: {p['hairline']};",
        f"  --enamel-anchor: {p['anchor']};",
        f"  --enamel-on-anchor: {p['onAnchor']};",
        f"  --enamel-accent: {p['accent']};",
        f"  --enamel-on-accent: {p['onAccent']};",
        "",
        "  /* Living mineral pigments */",
    ]
    for pname, phex in p["pigments"].items():
        lines.append(f"  --enamel-{pname}: {phex};")

    lines += [
        "",
        "  /* Curated non-slop typography */",
        f"  --enamel-font-display: {t['display']};",
        f"  --enamel-font-body: {t['body']};",
        f"  --enamel-font-mono: {t['mono']};",
        f"  --enamel-display-weight: {t['display_weight']};",
        f"  --enamel-display-tracking: {t['display_tracking']};",
        f"  --enamel-display-leading: {t['display_leading']};",
        f"  --enamel-body-size: {t['body_size']};",
        f"  --enamel-body-leading: {t['body_line_height']};",
        "",
        "  /* Material motion & optical light */",
        f"  --enamel-ease-enter: {m['ease_enter']};",
        f"  --enamel-ease-exit: {m['ease_exit']};",
        f"  --enamel-dur-control: {m['dur_control']};",
        f"  --enamel-dur-spatial: {m['dur_spatial']};",
        f"  --enamel-dur-atmosphere: {m['dur_atmosphere']};",
        f"  --enamel-sheen: {m['sheen']};",
        f"  --enamel-shadow-contact: {m['shadow_contact']};",
        f"  --enamel-shadow-ambient: {m['shadow_ambient']};",
        f"  --enamel-grain-opacity: {m['grain_opacity']};",
        "}",
    ]

    if p["scheme"] == "light":
        lines += [
            "",
            "@media (prefers-color-scheme: dark) {",
            "  :root {",
            "    color-scheme: dark;",
            f"    --enamel-ground: {d['ground']};",
            f"    --enamel-paper: {d['paper']};",
            f"    --enamel-ink: {d['ink']};",
            f"    --enamel-muted: {d['muted']};",
            f"    --enamel-hairline: {d['hairline']};",
            f"    --enamel-anchor: {d['anchor']};",
            f"    --enamel-on-anchor: {d['onAnchor']};",
            f"    --enamel-accent: {d['accent']};",
            f"    --enamel-on-accent: {d['onAccent']};",
            "  }",
            "}",
        ]
    lines.append("")
    return "\n".join(lines)


def compile_compose(key: str, p: dict) -> str:
    d = p["dark"]
    title = pascal(key)
    is_dark_native = p["scheme"] == "dark"
    primary_builder = "darkColorScheme" if is_dark_native else "lightColorScheme"
    default_dark = "true" if is_dark_native else "isSystemInDarkTheme()"
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — Jetpack Compose Material 3
package com.example.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

object Enamel{title}Colors {{
    val Ground   = Color({hex_to_0x(p['ground'])})
    val Paper    = Color({hex_to_0x(p['paper'])})
    val Ink      = Color({hex_to_0x(p['ink'])})
    val Muted    = Color({hex_to_0x(p['muted'])})
    val Hairline = Color({hex_to_0x(p['hairline'])})
    val Anchor   = Color({hex_to_0x(p['anchor'])})
    val OnAnchor = Color({hex_to_0x(p['onAnchor'])})
    val Accent   = Color({hex_to_0x(p['accent'])})
    val OnAccent = Color({hex_to_0x(p['onAccent'])})

    val DarkGround    = Color({hex_to_0x(d['ground'])})
    val DarkPaper     = Color({hex_to_0x(d['paper'])})
    val DarkInk       = Color({hex_to_0x(d['ink'])})
    val DarkMuted     = Color({hex_to_0x(d['muted'])})
    val DarkHairline  = Color({hex_to_0x(d['hairline'])})
    val DarkAnchor    = Color({hex_to_0x(d['anchor'])})
    val DarkOnAnchor  = Color({hex_to_0x(d['onAnchor'])})
    val DarkAccent    = Color({hex_to_0x(d['accent'])})
    val DarkOnAccent  = Color({hex_to_0x(d['onAccent'])})
}}

private val EnamelPrimaryScheme = {primary_builder}(
    primary          = Enamel{title}Colors.Anchor,
    onPrimary        = Enamel{title}Colors.OnAnchor,
    secondary        = Enamel{title}Colors.Accent,
    onSecondary      = Enamel{title}Colors.OnAccent,
    background       = Enamel{title}Colors.Ground,
    onBackground     = Enamel{title}Colors.Ink,
    surface          = Enamel{title}Colors.Paper,
    onSurface        = Enamel{title}Colors.Ink,
    onSurfaceVariant = Enamel{title}Colors.Muted,
    outline          = Enamel{title}Colors.Hairline,
)

private val EnamelDarkScheme = darkColorScheme(
    primary          = Enamel{title}Colors.DarkAnchor,
    onPrimary        = Enamel{title}Colors.DarkOnAnchor,
    secondary        = Enamel{title}Colors.DarkAccent,
    onSecondary      = Enamel{title}Colors.DarkOnAccent,
    background       = Enamel{title}Colors.DarkGround,
    onBackground     = Enamel{title}Colors.DarkInk,
    surface          = Enamel{title}Colors.DarkPaper,
    onSurface        = Enamel{title}Colors.DarkInk,
    onSurfaceVariant = Enamel{title}Colors.DarkMuted,
    outline          = Enamel{title}Colors.DarkHairline,
)

@Composable
fun EnamelTheme(
    darkTheme: Boolean = {default_dark},
    content: @Composable () -> Unit,
) {{
    MaterialTheme(
        colorScheme = if (darkTheme) EnamelDarkScheme else EnamelPrimaryScheme,
        content = content,
    )
}}
"""


def compile_swiftui(key: str, p: dict) -> str:
    d = p["dark"]
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — SwiftUI Adaptive Tokens
import SwiftUI
import UIKit

enum EnamelTheme {{
    enum Colors {{
        static let ground   = adaptive(light: {hex_to_swift(p['ground'])}, dark: {hex_to_swift(d['ground'])})
        static let paper    = adaptive(light: {hex_to_swift(p['paper'])}, dark: {hex_to_swift(d['paper'])})
        static let ink      = adaptive(light: {hex_to_swift(p['ink'])}, dark: {hex_to_swift(d['ink'])})
        static let muted    = adaptive(light: {hex_to_swift(p['muted'])}, dark: {hex_to_swift(d['muted'])})
        static let hairline = adaptive(light: {hex_to_swift(p['hairline'])}, dark: {hex_to_swift(d['hairline'])})
        static let anchor   = adaptive(light: {hex_to_swift(p['anchor'])}, dark: {hex_to_swift(d['anchor'])})
        static let onAnchor = adaptive(light: {hex_to_swift(p['onAnchor'])}, dark: {hex_to_swift(d['onAnchor'])})
        static let accent   = adaptive(light: {hex_to_swift(p['accent'])}, dark: {hex_to_swift(d['accent'])})
        static let onAccent = adaptive(light: {hex_to_swift(p['onAccent'])}, dark: {hex_to_swift(d['onAccent'])})

        private static func adaptive(light: UInt32, dark: UInt32) -> Color {{
            Color(uiColor: UIColor {{ traits in
                traits.userInterfaceStyle == .dark ? uiColor(dark) : uiColor(light)
            }})
        }}

        private static func uiColor(_ hex: UInt32) -> UIColor {{
            UIColor(
                red: CGFloat((hex >> 16) & 0xFF) / 255,
                green: CGFloat((hex >> 8) & 0xFF) / 255,
                blue: CGFloat(hex & 0xFF) / 255,
                alpha: 1
            )
        }}
    }}
}}
"""


def compile_flutter(key: str, p: dict) -> str:
    d = p["dark"]
    primary_brightness = "Brightness.dark" if p["scheme"] == "dark" else "Brightness.light"
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — Flutter Material 3
import 'package:flutter/material.dart';

class EnamelTheme {{
  static const ColorScheme primaryScheme = ColorScheme(
    brightness: {primary_brightness},
    primary: Color({hex_to_0x(p['anchor'])}),
    onPrimary: Color({hex_to_0x(p['onAnchor'])}),
    secondary: Color({hex_to_0x(p['accent'])}),
    onSecondary: Color({hex_to_0x(p['onAccent'])}),
    surface: Color({hex_to_0x(p['paper'])}),
    onSurface: Color({hex_to_0x(p['ink'])}),
    onSurfaceVariant: Color({hex_to_0x(p['muted'])}),
    outline: Color({hex_to_0x(p['hairline'])}),
    error: Color(0xFFB3261E),
    onError: Color(0xFFFFFFFF),
  );

  static const ColorScheme darkScheme = ColorScheme(
    brightness: Brightness.dark,
    primary: Color({hex_to_0x(d['anchor'])}),
    onPrimary: Color({hex_to_0x(d['onAnchor'])}),
    secondary: Color({hex_to_0x(d['accent'])}),
    onSecondary: Color({hex_to_0x(d['onAccent'])}),
    surface: Color({hex_to_0x(d['paper'])}),
    onSurface: Color({hex_to_0x(d['ink'])}),
    onSurfaceVariant: Color({hex_to_0x(d['muted'])}),
    outline: Color({hex_to_0x(d['hairline'])}),
    error: Color(0xFFF2B8B5),
    onError: Color(0xFF601410),
  );

  static ThemeData primary() => ThemeData(
        useMaterial3: true,
        colorScheme: primaryScheme,
        scaffoldBackgroundColor: const Color({hex_to_0x(p['ground'])}),
      );

  static ThemeData dark() => ThemeData(
        useMaterial3: true,
        colorScheme: darkScheme,
        scaffoldBackgroundColor: const Color({hex_to_0x(d['ground'])}),
      );
}}
"""


def compile_rn(key: str, p: dict) -> str:
    primary = {k: p[k] for k in ("ground", "paper", "ink", "muted", "hairline", "anchor", "onAnchor", "accent", "onAccent")}
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — React Native Tokens
export const enamelTheme = {{
  palette: '{key}',
  scheme: '{p['scheme']}',
  primary: {json.dumps(primary, indent=4)},
  dark: {json.dumps(p['dark'], indent=4)},
}} as const;
"""


def compile_design_md(key: str, p: dict, typo_key: str, t: dict, m: dict) -> str:
    pigment_lines = "\n".join(f"- `{name}`: `{val}`" for name, val in p["pigments"].items())
    return f"""# DESIGN.md — Enamel ({p['name']} · {t['name']})

> Light: {p['light']}
> Material Optics: {m['material']}

## Surface & Ink
- `ground`: `{p['ground']}` (`scheme`: `{p['scheme']}`)
- `paper`: `{p['paper']}`
- `ink`: `{p['ink']}`
- `muted`: `{p['muted']}`
- `hairline`: `{p['hairline']}`
- `anchor`: `{p['anchor']}` (`onAnchor`: `{p['onAnchor']}`) — primary actions & readable colored text
- `accent`: `{p['accent']}` (`onAccent`: `{p['onAccent']}`) — tactile fill/switch only (pair with `onAccent`, never small text on light ground)

## Living Pigments
{pigment_lines}

## Typography (`{typo_key}`)
- `display`: `{t['display']}` (weight `{t['display_weight']}`, tracking `{t['display_tracking']}`, leading `{t['display_leading']}`)
- `body`: `{t['body']}` (`{t['body_size']}`, leading `{t['body_line_height']}`)
- `mono`: `{t['mono']}` (`tabular-nums`)
- Google Fonts: `{t['google_fonts']}`

## Material Motion & Optics
- Enter: `{m['ease_enter']}` (`{m['dur_control']}` controls · `{m['dur_spatial']}` spatial · `{m['dur_atmosphere']}` atmosphere)
- Exit: `{m['ease_exit']}`
- Feel: {m['feel']}

## Core Guardrails
- Choose an unconstrained spatial architecture from `references/space.md` (never default to stacked box grids).
- Respect the 60 / 25 / 12 / 3 natural proportion law; use physical specular light, zero synthetic neon slop.
- Never use `transition: all` or `scale(0)` reveals; always honor `prefers-reduced-motion` and `:focus-visible`.
- Start silent, earn every word; name features with single grounded nouns.
"""


def main() -> int:
    use_safe_console()
    parser = argparse.ArgumentParser(description="Compile Enamel unified design tokens for web and optional native platforms.")
    parser.add_argument("--palette", default=None, help="Palette key from data/palettes.json (default: sunlit)")
    parser.add_argument("--typography", default=None, help="Typography key from data/typography.json (default: palette recommendation)")
    parser.add_argument("--from-brief", metavar="PATH", help="Read palette & typography directly from an ENAMEL.md brief")
    parser.add_argument(
        "--targets",
        nargs="+",
        choices=ALL_TARGETS,
        default=DEFAULT_TARGETS,
        help="Output targets (default: css design-md)",
    )
    parser.add_argument("--out", default="./theme", help="Output directory")
    parser.add_argument("--list", action="store_true", help="List available palettes and typography pairings")
    args = parser.parse_args()

    palettes, optics, typography = load_data()
    if args.list:
        print(f"Palettes ({len(palettes)}):")
        for k, v in palettes.items():
            print(f"  - {k:11s} ({v['scheme']:5s}): {v['light']}")
        print(f"\nTypography ({len(typography)}):")
        for k, v in typography.items():
            print(f"  - {k:23s}: {v['name']} ({v['posture']})")
        return 0

    pal_key = args.palette or "sunlit"
    typo_key = args.typography

    if args.from_brief:
        meta = parse_enamel_brief(Path(args.from_brief))
        if not args.palette:
            pal_key = meta["palette"]
        if not args.typography:
            typo_key = meta["typography"]

    if pal_key == "custom":
        raise SystemExit("This ENAMEL.md is an open brief with custom tokens; use its :root block directly, or pass --palette.")
    if pal_key not in palettes:
        raise SystemExit(f"Unknown palette '{pal_key}'. Available: {', '.join(palettes)}")

    p = palettes[pal_key]
    if not typo_key:
        typo_key = p.get("recommended_typography", "porcelain-editorial")
    if typo_key not in typography:
        raise SystemExit(f"Unknown typography '{typo_key}'. Available: {', '.join(typography)}")

    t = typography[typo_key]
    m = optics[p.get("recommended_motion", "porcelain")]

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = {
        "css": ("enamel.css", compile_css(pal_key, p, typo_key, t, m)),
        "design-md": ("DESIGN.md", compile_design_md(pal_key, p, typo_key, t, m)),
        "compose": ("EnamelTheme.kt", compile_compose(pal_key, p)),
        "swiftui": ("EnamelTheme.swift", compile_swiftui(pal_key, p)),
        "flutter": ("enamel_theme.dart", compile_flutter(pal_key, p)),
        "rn": ("enamelTheme.ts", compile_rn(pal_key, p)),
    }

    for target in args.targets:
        filename, content = outputs[target]
        path = out_dir / filename
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
