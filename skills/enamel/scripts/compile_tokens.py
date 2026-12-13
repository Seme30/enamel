#!/usr/bin/env python3
"""Enamel token & DESIGN.md compiler (zero external dependencies).

Compiles any palette from data/palettes.json into:
  - css       -> enamel.css (CSS custom properties + light/dark utility tokens)
  - compose   -> EnamelTheme.kt (Jetpack Compose Material 3 ColorScheme)
  - swiftui   -> EnamelTheme.swift (SwiftUI adaptive Color tokens)
  - flutter   -> enamel_theme.dart (Flutter Material 3 ColorScheme)
  - rn        -> enamelTheme.ts (React Native light/dark token object)
  - design-md -> DESIGN.md (Cross-agent project design contract)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "palettes.json"
ALL_TARGETS = ("css", "compose", "swiftui", "flutter", "rn", "design-md")


def load_palettes() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))["palettes"]


def hex_to_0x(color: str, alpha: str = "FF") -> str:
    return f"0x{alpha}{color.lstrip('#').upper()}"


def hex_to_swift_hex(color: str) -> str:
    return f"0x{color.lstrip('#').upper()}"


def pascal(name: str) -> str:
    return "".join(part.capitalize() for part in name.replace("_", "-").split("-"))


def compile_css(key: str, p: dict) -> str:
    sc = p["showcase"]
    ul = p["utility"]["light"]
    ud = p["utility"]["dark"]
    lines = [
        f"/* Enamel Palette: {p['name']} ({key}) — Handwritten CSS tokens */",
        ":root {",
        f"  color-scheme: {sc['scheme']};",
        f"  --enamel-ground: {sc['ground']};",
        f"  --enamel-paper: {sc['paper']};",
        f"  --enamel-hero: {sc['hero']};",
        f"  --enamel-ink: {sc['ink']};",
        f"  --enamel-muted: {sc['muted']};",
        f"  --enamel-anchor: {sc['anchor']};",
        f"  --enamel-on-anchor: {sc['onAnchor']};",
        "",
        "  /* Daylight pigments (use one flat fill per vessel or band) */",
    ]
    for pname, phex in sc["pigments"].items():
        lines.append(f"  --enamel-{pname}: {phex};")
    lines += [
        "",
        "  /* Utility tokens (light) */",
        f"  --app-canvas: {ul['canvas']};",
        f"  --app-surface: {ul['surface']};",
        f"  --app-ink: {ul['ink']};",
        f"  --app-muted: {ul['muted']};",
        f"  --app-hairline: {ul['hairline']};",
        f"  --app-primary: {ul['primary']};",
        f"  --app-on-primary: {ul['onPrimary']};",
        f"  --app-primary-soft: {ul['primarySoft']};",
        f"  --app-accent: {ul['accent']};",
        f"  --app-on-accent: {ul['onAccent']};",
        "",
        "  --font-sans: 'Avenir Next', 'Helvetica Neue', -apple-system, BlinkMacSystemFont, sans-serif;",
        "  --font-serif: 'Iowan Old Style', 'Palatino Linotype', Georgia, serif;",
        "  --ease-enamel: cubic-bezier(0.22, 1, 0.36, 1);",
        "}",
        "",
        "@media (prefers-color-scheme: dark) {",
        "  :root {",
        f"    --app-canvas: {ud['canvas']};",
        f"    --app-surface: {ud['surface']};",
        f"    --app-ink: {ud['ink']};",
        f"    --app-muted: {ud['muted']};",
        f"    --app-hairline: {ud['hairline']};",
        f"    --app-primary: {ud['primary']};",
        f"    --app-on-primary: {ud['onPrimary']};",
        f"    --app-primary-soft: {ud['primarySoft']};",
        f"    --app-accent: {ud['accent']};",
        f"    --app-on-accent: {ud['onAccent']};",
        "  }",
        "}",
        "",
    ]
    return "\n".join(lines)


def compile_compose(key: str, p: dict) -> str:
    ul = p["utility"]["light"]
    ud = p["utility"]["dark"]
    title = pascal(key)
    return f"""// Enamel Palette: {p['name']} ({key}) — Jetpack Compose Material 3
package com.example.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

object Enamel{title}Colors {{
    val LightCanvas      = Color({hex_to_0x(ul['canvas'])})
    val LightSurface     = Color({hex_to_0x(ul['surface'])})
    val LightInk         = Color({hex_to_0x(ul['ink'])})
    val LightMuted       = Color({hex_to_0x(ul['muted'])})
    val LightHairline    = Color({hex_to_0x(ul['hairline'])})
    val LightPrimary     = Color({hex_to_0x(ul['primary'])})
    val LightOnPrimary   = Color({hex_to_0x(ul['onPrimary'])})
    val LightPrimarySoft = Color({hex_to_0x(ul['primarySoft'])})
    val LightAccent      = Color({hex_to_0x(ul['accent'])})
    val LightOnAccent    = Color({hex_to_0x(ul['onAccent'])})

    val DarkCanvas       = Color({hex_to_0x(ud['canvas'])})
    val DarkSurface      = Color({hex_to_0x(ud['surface'])})
    val DarkInk          = Color({hex_to_0x(ud['ink'])})
    val DarkMuted        = Color({hex_to_0x(ud['muted'])})
    val DarkHairline     = Color({hex_to_0x(ud['hairline'])})
    val DarkPrimary      = Color({hex_to_0x(ud['primary'])})
    val DarkOnPrimary    = Color({hex_to_0x(ud['onPrimary'])})
    val DarkPrimarySoft  = Color({hex_to_0x(ud['primarySoft'])})
    val DarkAccent       = Color({hex_to_0x(ud['accent'])})
    val DarkOnAccent     = Color({hex_to_0x(ud['onAccent'])})
}}

private val EnamelLightScheme = lightColorScheme(
    primary            = Enamel{title}Colors.LightPrimary,
    onPrimary          = Enamel{title}Colors.LightOnPrimary,
    primaryContainer   = Enamel{title}Colors.LightPrimarySoft,
    onPrimaryContainer = Enamel{title}Colors.LightInk,
    secondary          = Enamel{title}Colors.LightAccent,
    onSecondary        = Enamel{title}Colors.LightOnAccent,
    background         = Enamel{title}Colors.LightCanvas,
    onBackground       = Enamel{title}Colors.LightInk,
    surface            = Enamel{title}Colors.LightSurface,
    onSurface          = Enamel{title}Colors.LightInk,
    onSurfaceVariant   = Enamel{title}Colors.LightMuted,
    outline            = Enamel{title}Colors.LightHairline,
    outlineVariant     = Enamel{title}Colors.LightHairline,
    error              = Color({hex_to_0x(ul['error'])}),
    onError            = Color({hex_to_0x(ul['onError'])}),
)

private val EnamelDarkScheme = darkColorScheme(
    primary            = Enamel{title}Colors.DarkPrimary,
    onPrimary          = Enamel{title}Colors.DarkOnPrimary,
    primaryContainer   = Enamel{title}Colors.DarkPrimarySoft,
    onPrimaryContainer = Enamel{title}Colors.DarkInk,
    secondary          = Enamel{title}Colors.DarkAccent,
    onSecondary        = Enamel{title}Colors.DarkOnAccent,
    background         = Enamel{title}Colors.DarkCanvas,
    onBackground       = Enamel{title}Colors.DarkInk,
    surface            = Enamel{title}Colors.DarkSurface,
    onSurface          = Enamel{title}Colors.DarkInk,
    onSurfaceVariant   = Enamel{title}Colors.DarkMuted,
    outline            = Enamel{title}Colors.DarkHairline,
    outlineVariant     = Enamel{title}Colors.DarkHairline,
    error              = Color({hex_to_0x(ud['error'])}),
    onError            = Color({hex_to_0x(ud['onError'])}),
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
    ul = p["utility"]["light"]
    ud = p["utility"]["dark"]
    return f"""// Enamel Palette: {p['name']} ({key}) — SwiftUI Adaptive Tokens
import SwiftUI
import UIKit

enum EnamelTheme {{
    enum Colors {{
        static let canvas      = adaptive(light: {hex_to_swift_hex(ul['canvas'])}, dark: {hex_to_swift_hex(ud['canvas'])})
        static let surface     = adaptive(light: {hex_to_swift_hex(ul['surface'])}, dark: {hex_to_swift_hex(ud['surface'])})
        static let ink         = adaptive(light: {hex_to_swift_hex(ul['ink'])}, dark: {hex_to_swift_hex(ud['ink'])})
        static let muted       = adaptive(light: {hex_to_swift_hex(ul['muted'])}, dark: {hex_to_swift_hex(ud['muted'])})
        static let hairline    = adaptive(light: {hex_to_swift_hex(ul['hairline'])}, dark: {hex_to_swift_hex(ud['hairline'])})
        static let primary     = adaptive(light: {hex_to_swift_hex(ul['primary'])}, dark: {hex_to_swift_hex(ud['primary'])})
        static let onPrimary   = adaptive(light: {hex_to_swift_hex(ul['onPrimary'])}, dark: {hex_to_swift_hex(ud['onPrimary'])})
        static let primarySoft = adaptive(light: {hex_to_swift_hex(ul['primarySoft'])}, dark: {hex_to_swift_hex(ud['primarySoft'])})
        static let accent      = adaptive(light: {hex_to_swift_hex(ul['accent'])}, dark: {hex_to_swift_hex(ud['accent'])})
        static let onAccent    = adaptive(light: {hex_to_swift_hex(ul['onAccent'])}, dark: {hex_to_swift_hex(ud['onAccent'])})
        static let error       = adaptive(light: {hex_to_swift_hex(ul['error'])}, dark: {hex_to_swift_hex(ud['error'])})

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
    ul = p["utility"]["light"]
    ud = p["utility"]["dark"]
    return f"""// Enamel Palette: {p['name']} ({key}) — Flutter Material 3
import 'package:flutter/material.dart';

class EnamelTheme {{
  static const ColorScheme lightScheme = ColorScheme(
    brightness: Brightness.light,
    primary: Color({hex_to_0x(ul['primary'])}),
    onPrimary: Color({hex_to_0x(ul['onPrimary'])}),
    primaryContainer: Color({hex_to_0x(ul['primarySoft'])}),
    onPrimaryContainer: Color({hex_to_0x(ul['ink'])}),
    secondary: Color({hex_to_0x(ul['accent'])}),
    onSecondary: Color({hex_to_0x(ul['onAccent'])}),
    surface: Color({hex_to_0x(ul['surface'])}),
    onSurface: Color({hex_to_0x(ul['ink'])}),
    onSurfaceVariant: Color({hex_to_0x(ul['muted'])}),
    outline: Color({hex_to_0x(ul['hairline'])}),
    error: Color({hex_to_0x(ul['error'])}),
    onError: Color({hex_to_0x(ul['onError'])}),
  );

  static const ColorScheme darkScheme = ColorScheme(
    brightness: Brightness.dark,
    primary: Color({hex_to_0x(ud['primary'])}),
    onPrimary: Color({hex_to_0x(ud['onPrimary'])}),
    primaryContainer: Color({hex_to_0x(ud['primarySoft'])}),
    onPrimaryContainer: Color({hex_to_0x(ud['ink'])}),
    secondary: Color({hex_to_0x(ud['accent'])}),
    onSecondary: Color({hex_to_0x(ud['onAccent'])}),
    surface: Color({hex_to_0x(ud['surface'])}),
    onSurface: Color({hex_to_0x(ud['ink'])}),
    onSurfaceVariant: Color({hex_to_0x(ud['muted'])}),
    outline: Color({hex_to_0x(ud['hairline'])}),
    error: Color({hex_to_0x(ud['error'])}),
    onError: Color({hex_to_0x(ud['onError'])}),
  );

  static ThemeData light() => ThemeData(
        useMaterial3: true,
        colorScheme: lightScheme,
        scaffoldBackgroundColor: const Color({hex_to_0x(ul['canvas'])}),
      );

  static ThemeData dark() => ThemeData(
        useMaterial3: true,
        colorScheme: darkScheme,
        scaffoldBackgroundColor: const Color({hex_to_0x(ud['canvas'])}),
      );
}}
"""


def compile_rn(key: str, p: dict) -> str:
    ul = p["utility"]["light"]
    ud = p["utility"]["dark"]
    return f"""// Enamel Palette: {p['name']} ({key}) — React Native Tokens
export const enamelTheme = {{
  palette: '{key}',
  light: {json.dumps(ul, indent=4)},
  dark: {json.dumps(ud, indent=4)},
}} as const;

export type EnamelScheme = typeof enamelTheme.light;
"""


def compile_design_md(key: str, p: dict, mode: str) -> str:
    sc = p["showcase"]
    ul = p["utility"]["light"]
    ud = p["utility"]["dark"]
    pigment_lines = "\n".join(f"  - `{name}`: `{val}`" for name, val in sc["pigments"].items())
    return f"""# DESIGN.md — Enamel ({p['name']})

> Generated with Enamel (`palette: {key}`, `mode: {mode}`).
> Physical pigment color, handwritten fluid layout, and mute-button copy.

## Mode
- **Primary mode:** `{mode}` (`showcase` for marketing/web, `utility` for daily-use apps)
- **Mood:** {p['mood']}

## Tokens

### Web Showcase Pigments
- `ground`: `{sc['ground']}`
- `paper`: `{sc['paper']}`
- `hero`: `{sc['hero']}`
- `ink`: `{sc['ink']}`
- `muted`: `{sc['muted']}`
- `anchor`: `{sc['anchor']}` (`onAnchor`: `{sc['onAnchor']}`)
- Flat vessel pigments (one solid fill per vessel/band):
{pigment_lines}

### App Utility (Light / Dark)
| Role | Light | Dark |
| --- | --- | --- |
| Canvas | `{ul['canvas']}` | `{ud['canvas']}` |
| Surface | `{ul['surface']}` | `{ud['surface']}` |
| Ink | `{ul['ink']}` | `{ud['ink']}` |
| Muted | `{ul['muted']}` | `{ud['muted']}` |
| Hairline | `{ul['hairline']}` | `{ud['hairline']}` |
| Primary | `{ul['primary']}` (on: `{ul['onPrimary']}`) | `{ud['primary']}` (on: `{ud['onPrimary']}`) |
| Primary Soft | `{ul['primarySoft']}` | `{ud['primarySoft']}` |
| Accent | `{ul['accent']}` (on: `{ul['onAccent']}`) | `{ud['accent']}` (on: `{ud['onAccent']}`) |

## Non-Negotiable Rules
1. **Solid pigment, never synthetic gradients.** No gradient headlines, no chromatic glow shadows, no multi-stop neon fills.
2. **Cut every subtitle first.** Delete `// EYEBROW` labels, ALL-CAPS feature pills, and helper text under obvious controls.
3. **Show the real thing.** Real product clips, screenshots, and thumbnails beat icon-plus-paragraph cards.
4. **Fluid handwritten CSS (web).** Full-bleed `width: 100%` bands and `clamp()` / `vw` rhythm—no fixed `max-w-7xl mx-auto` utility grids.
5. **Pre-AI names.** Single concrete nouns over two-word `[Vibe]+[Tech]` compounds.
"""


TARGET_FILES = {
    "css": "enamel.css",
    "compose": "EnamelTheme.kt",
    "swiftui": "EnamelTheme.swift",
    "flutter": "enamel_theme.dart",
    "rn": "enamelTheme.ts",
    "design-md": "DESIGN.md",
}


def main() -> int:
    palettes = load_palettes()
    parser = argparse.ArgumentParser(description="Compile Enamel palettes into platform tokens and DESIGN.md.")
    parser.add_argument("--list", action="store_true", help="List available palettes")
    parser.add_argument("--palette", default="sunlit", choices=sorted(palettes.keys()), help="Palette key")
    parser.add_argument("--mode", default="showcase", choices=("showcase", "utility"), help="Primary mode for DESIGN.md")
    parser.add_argument(
        "--targets",
        nargs="+",
        default=list(ALL_TARGETS),
        choices=list(ALL_TARGETS),
        help="Target formats to generate",
    )
    parser.add_argument("--out", default="-", help="Output directory (or '-' to print a single target to stdout)")
    args = parser.parse_args()

    if args.list:
        for k, v in palettes.items():
            print(f"{k:12s} {v['name']:12s} — {v['mood']}")
        return 0

    palette = palettes[args.palette]
    generators = {
        "css": lambda: compile_css(args.palette, palette),
        "compose": lambda: compile_compose(args.palette, palette),
        "swiftui": lambda: compile_swiftui(args.palette, palette),
        "flutter": lambda: compile_flutter(args.palette, palette),
        "rn": lambda: compile_rn(args.palette, palette),
        "design-md": lambda: compile_design_md(args.palette, palette, args.mode),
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
