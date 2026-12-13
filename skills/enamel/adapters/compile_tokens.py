#!/usr/bin/env python3
"""Optional Enamel platform token & DESIGN.md compiler (zero dependencies).

Defaults to generating CSS + DESIGN.md. Pass explicit --targets to also export
native platform schemes (compose, swiftui, flutter, rn).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "palettes.json"
ALL_TARGETS = ("css", "design-md", "compose", "swiftui", "flutter", "rn")
DEFAULT_TARGETS = ["css", "design-md"]


def load_palettes() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))["palettes"]


def hex_to_0x(color: str) -> str:
    return f"0xFF{color.lstrip('#').upper()}"


def hex_to_swift(color: str) -> str:
    return f"0x{color.lstrip('#').upper()}"


def pascal(name: str) -> str:
    return "".join(part.capitalize() for part in name.replace("_", "-").split("-"))


def compile_css(key: str, p: dict) -> str:
    d = p["dark"]
    lines = [
        f"/* Enamel Pigment Study: {p['name']} ({key}) */",
        ":root {",
        f"  color-scheme: {p['scheme']};",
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
        "}",
        "",
        "@media (prefers-color-scheme: dark) {",
        "  :root {",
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
        "",
    ]
    return "\n".join(lines)


def compile_compose(key: str, p: dict) -> str:
    d = p["dark"]
    title = pascal(key)
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — Jetpack Compose Material 3
package com.example.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

object Enamel{title}Colors {{
    val LightGround   = Color({hex_to_0x(p['ground'])})
    val LightPaper    = Color({hex_to_0x(p['paper'])})
    val LightInk      = Color({hex_to_0x(p['ink'])})
    val LightMuted    = Color({hex_to_0x(p['muted'])})
    val LightHairline = Color({hex_to_0x(p['hairline'])})
    val LightAnchor   = Color({hex_to_0x(p['anchor'])})
    val LightOnAnchor = Color({hex_to_0x(p['onAnchor'])})
    val LightAccent   = Color({hex_to_0x(p['accent'])})
    val LightOnAccent = Color({hex_to_0x(p['onAccent'])})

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

private val EnamelLightScheme = lightColorScheme(
    primary          = Enamel{title}Colors.LightAnchor,
    onPrimary        = Enamel{title}Colors.LightOnAnchor,
    secondary        = Enamel{title}Colors.LightAccent,
    onSecondary      = Enamel{title}Colors.LightOnAccent,
    background       = Enamel{title}Colors.LightGround,
    onBackground     = Enamel{title}Colors.LightInk,
    surface          = Enamel{title}Colors.LightPaper,
    onSurface        = Enamel{title}Colors.LightInk,
    onSurfaceVariant = Enamel{title}Colors.LightMuted,
    outline          = Enamel{title}Colors.LightHairline,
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
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {{
    MaterialTheme(
        colorScheme = if (darkTheme) EnamelDarkScheme else EnamelLightScheme,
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
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — Flutter Material 3
import 'package:flutter/material.dart';

class EnamelTheme {{
  static const ColorScheme lightScheme = ColorScheme(
    brightness: Brightness.light,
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

  static ThemeData light() => ThemeData(
        useMaterial3: true,
        colorScheme: lightScheme,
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
    light = {k: p[k] for k in ("ground", "paper", "ink", "muted", "hairline", "anchor", "onAnchor", "accent", "onAccent")}
    return f"""// Enamel Pigment Study: {p['name']} ({key}) — React Native Tokens
export const enamelTheme = {{
  palette: '{key}',
  light: {json.dumps(light, indent=4)},
  dark: {json.dumps(p['dark'], indent=4)},
}} as const;
"""


def compile_design_md(key: str, p: dict) -> str:
    pigment_lines = "\n".join(f"- `{name}`: `{val}`" for name, val in p["pigments"].items())
    return f"""# DESIGN.md — Enamel ({p['name']})

> Light: {p['light']}

## Surface & Ink
- `ground`: `{p['ground']}`
- `paper`: `{p['paper']}`
- `ink`: `{p['ink']}`
- `muted`: `{p['muted']}`
- `hairline`: `{p['hairline']}`
- `anchor`: `{p['anchor']}` (`onAnchor`: `{p['onAnchor']}`)
- `accent`: `{p['accent']}` (`onAccent`: `{p['onAccent']}`)

## Living Pigments
{pigment_lines}

## Craft Pillars
1. **Unconstrained space:** Choose a spatial composition from the subject's metaphor—never default to stacked rectangular grids.
2. **Physical light & mineral pigment:** Real porcelain luster and warm layered shadows are welcome; synthetic RGB neon gradients and laser glows are banned.
3. **Real tactile artifacts:** Sunlit photography, sculptural forms, and real content beat icon-plus-paragraph cards.
4. **Start silent, earn every word:** Cut decorative `// EYEBROW` labels, hype pills, and redundant UI helper text.
5. **Pre-AI names:** Single concrete nouns over two-word `[Vibe]+[Tech]` compounds.
"""


TARGET_FILES = {
    "css": "enamel.css",
    "design-md": "DESIGN.md",
    "compose": "EnamelTheme.kt",
    "swiftui": "EnamelTheme.swift",
    "flutter": "enamel_theme.dart",
    "rn": "enamelTheme.ts",
}


def main() -> int:
    palettes = load_palettes()
    parser = argparse.ArgumentParser(description="Compile Enamel pigment studies into platform tokens and DESIGN.md.")
    parser.add_argument("--list", action="store_true", help="List available pigment studies")
    parser.add_argument("--palette", default="sunlit", choices=sorted(palettes.keys()), help="Pigment study key")
    parser.add_argument(
        "--targets",
        nargs="+",
        default=DEFAULT_TARGETS,
        choices=list(ALL_TARGETS),
        help="Target outputs (default: css design-md)",
    )
    parser.add_argument("--out", default="-", help="Output directory (or '-' for stdout)")
    args = parser.parse_args()

    if args.list:
        for k, v in palettes.items():
            print(f"{k:10s} {v['name']:10s} — {v['light']}")
        return 0

    palette = palettes[args.palette]
    generators = {
        "css": lambda: compile_css(args.palette, palette),
        "design-md": lambda: compile_design_md(args.palette, palette),
        "compose": lambda: compile_compose(args.palette, palette),
        "swiftui": lambda: compile_swiftui(args.palette, palette),
        "flutter": lambda: compile_flutter(args.palette, palette),
        "rn": lambda: compile_rn(args.palette, palette),
    }

    if args.out == "-":
        for t in args.targets:
            if len(args.targets) > 1:
                print(f"/* === {TARGET_FILES[t]} === */")
            print(generators[t]())
        return 0

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for t in args.targets:
        dest = out_dir / TARGET_FILES[t]
        dest.write_text(generators[t](), encoding="utf-8")
        print(f"Wrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
