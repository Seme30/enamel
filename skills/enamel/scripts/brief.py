#!/usr/bin/env python3
"""Enamel Design Intelligence & Persistent ENAMEL.md Brief Generator (zero dependencies).

Translates a plain-language user request into a verified 5-Line Creative Brief,
matching across WCAG/OKLCH palettes, curated non-slop typography pairings,
floating navigation paradigms, material optics, and unconstrained spatial architectures.

Examples:
    python3 <enamel>/scripts/brief.py "a neighborhood sourdough bakery and flour mill"
    python3 <enamel>/scripts/brief.py "deep ocean bathysphere sonar telemetry" --write ./ENAMEL.md
    python3 <enamel>/scripts/brief.py --check ./ENAMEL.md
    python3 <enamel>/scripts/brief.py --list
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


SUBJECT_LIMIT = 240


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


def gloss_line(b: dict) -> str:
    return f"- **English gloss:** {clean_subject(b['gloss'])}\n" if b.get("gloss") else ""


def mostly_non_latin(prompt: str) -> bool:
    letters = [c for c in prompt if c.isalpha()]
    return bool(letters) and sum(c.isascii() for c in letters) < len(letters) / 2


def clean_subject(prompt: str) -> str:
    text = re.sub(r"[#`<>|*_\[\]\\]", "", " ".join(prompt.split())).strip()
    return text if len(text) <= SUBJECT_LIMIT else text[:SUBJECT_LIMIT].rstrip() + "…"


LEGACY_TODO_RE = re.compile(r"^\s*- \*\*(?!Subject:)[^*\n]+:\*\* TODO\b|^\s*- TODO:|^\s*--enamel-[a-z-]+: TODO;", re.M)


def enamel_dir_hint() -> str:
    root = Path(__file__).resolve().parent.parent
    try:
        return "~/" + root.relative_to(Path.home()).as_posix()
    except ValueError:
        return root.as_posix()

NAVIGATIONS_PATH = DATA_DIR / "navigations.json"

# Narrow, domain-specific synonym clusters (never include unrelated palette keys).
SYNONYMS: dict[str, list[str]] = {
    "space": ["galactic", "stars", "cosmos", "planet", "astronomy", "observatory", "moon", "orbit", "telescope"],
    "desert": ["arid", "sand", "dune", "dunes", "alkali", "salt", "barren", "monolith", "soulless"],
    "greenery": ["green", "forest", "leaf", "leaves", "solarpunk", "botanical", "garden", "ecology", "waterfall"],
    "wasteland": ["apocalyptic", "post-apocalyptic", "madmax", "corten", "ruin", "ruins", "scrap", "citadel", "canyon"],
    "ocean": ["sea", "underwater", "trench", "bathysphere", "submarine", "sonar", "marine", "abyss", "hydrothermal"],
    "mountain": ["alpine", "cloud", "clouds", "himalayan", "monastery", "summit", "altitude", "ridge", "mist", "glacier"],
    "bakery": ["bread", "sourdough", "flour", "cafe", "coffee", "cappuccino", "roaster", "chocolate", "pastry", "pottery", "clay", "ceramic"],
    "museum": ["archive", "fossil", "library", "history", "catalog", "exhibition", "specimen", "book"],
    "utility": ["dashboard", "fintech", "banking", "treasury", "finance", "saas", "notes", "editor", "tracker", "ledger", "productivity"],
    "nocturnal": ["sleep", "breathwork", "meditation", "audio", "podcast", "music", "vinyl", "midnight", "evening", "jazz", "candle"],
    "studio": ["portfolio", "design", "agency", "creative", "showcase", "colorful", "joyful", "blissful", "porcelain"],
}

UTILITY_WORDS = {
    "app", "dashboard", "fintech", "banking", "treasury", "finance", "saas",
    "notes", "editor", "tracker", "ledger", "productivity", "journal", "admin",
    "utility", "workbench", "crm", "inbox", "calendar", "platform", "operations", "enterprise",
    "console", "portal", "erp", "analytics", "monitoring", "backoffice", "intranet",
}
TOOL_PALETTES = ("ledger", "chalk", "fjord", "garden", "coast", "signal")

DARK_CUE_WORDS = {"dark", "night", "midnight", "nocturnal", "moody", "evening", "abyss", "subterranean"}
LIGHT_CUE_WORDS = {"light", "daylight", "bright", "sunlit", "morning", "airy", "sunny"}


def load_registries() -> tuple[dict, dict, dict, dict]:
    pal_doc = json.loads(PALETTES_PATH.read_text(encoding="utf-8"))
    palettes = pal_doc["palettes"]
    optics = pal_doc["material_optics"]
    typography = json.loads(TYPOGRAPHY_PATH.read_text(encoding="utf-8"))["pairings"]
    navigations = json.loads(NAVIGATIONS_PATH.read_text(encoding="utf-8"))["navigations"]
    return palettes, optics, typography, navigations


def extract_words(text: str) -> set[str]:
    """Whole-word tokens only (splits hyphenated compounds into both full and parts)."""
    raw = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)?", text.lower())
    words: set[str] = set()
    for tok in raw:
        words.add(tok)
        if "-" in tok:
            words.update(tok.split("-"))
    return words


def expand_synonyms(exact_words: set[str]) -> dict[str, set[str]]:
    """Return synonym groups triggered by exact whole-word prompt matches."""
    triggered: dict[str, set[str]] = {}
    for canonical, syns in SYNONYMS.items():
        group = {canonical, *syns}
        if exact_words & group:
            triggered[canonical] = group - exact_words
    return triggered


def score_entry(
    exact_words: set[str],
    syn_groups: dict[str, set[str]],
    key: str,
    entry: dict,
) -> tuple[float, list[str]]:
    score = 0.0
    matched: list[str] = []

    key_parts = set(key.split("-"))
    name_words = extract_words(entry.get("name", ""))
    tags = {t.lower() for t in entry.get("tags", [])}
    mood_words = extract_words(entry.get("mood", ""))

    # 1. Exact literal key match (ONLY against literal prompt words, never substrings or synonyms)
    if key in exact_words or (len(key_parts) > 1 and key_parts.issubset(exact_words)):
        score += 8.0
        matched.append(key)

    # 2. Exact whole-word matches on name, tags, and mood
    name_hits = exact_words & name_words
    if name_hits:
        score += 3.0 * len(name_hits)
        matched.extend(sorted(name_hits))

    tag_hits = exact_words & tags
    if tag_hits:
        score += 3.2 * len(tag_hits)
        matched.extend(sorted(tag_hits))

    mood_hits = exact_words & mood_words
    if mood_hits:
        score += 1.4 * len(mood_hits)
        matched.extend(sorted(mood_hits))

    # 3. Attenuated, capped synonym contribution (at most 1.6 per triggered group)
    for group_words in syn_groups.values():
        syn_tag_hits = group_words & tags
        syn_mood_hits = group_words & mood_words
        group_score = min(1.6, 0.75 * len(syn_tag_hits) + 0.35 * len(syn_mood_hits))
        if group_score > 0:
            score += group_score

    # 4. Whole-word scheme tie-breaker (only when user explicitly mentions dark/light)
    if exact_words & DARK_CUE_WORDS and entry.get("scheme") == "dark":
        score += 1.8
    if exact_words & LIGHT_CUE_WORDS and entry.get("scheme") == "light":
        score += 1.8

    # Deduplicate matched cues preserving order
    unique_matched = list(dict.fromkeys(matched))
    return round(score, 2), unique_matched


EXPRESSIVE_WORDS = {"showcase", "monograph", "exhibition", "gallery", "editorial", "cinema", "world"}
EXPLORATORY_WORDS = EXPRESSIVE_WORDS | {
    "portfolio", "museum", "game", "toy", "interactive", "experimental", "art", "artist",
    "story", "storytelling", "immersive", "installation", "studio", "observatory", "planetarium", "photography",
}
NOVELTY_SPACES = {
    "Sunlit Atelier Table",
    "Orbital / Constellation Field",
    "Pinned Spatial Journey",
    "Pannable Specimen Wall",
    "Diagonal Ribbon & Horizon Drift",
}


def detect_posture(exact_words: set[str], pairing: dict) -> tuple[str, bool]:
    utility_hits = exact_words & UTILITY_WORDS
    is_expressive_override = bool(exact_words & EXPRESSIVE_WORDS)
    if utility_hits and not is_expressive_override:
        return "Instrumental · Crisp/Quiet", True
    return pairing.get("posture", "Expressive · Sculptural"), False


OPEN_HINT = (
    "No registry preset fits this subject, so none was chosen. Fill every field in ENAMEL.md still marked TODO "
    "from the subject itself: who uses it, what they already trust, and what they came to do. "
    "Do not borrow a preset just because it is the first one listed. "
    "`brief.py --check ENAMEL.md` fails until every such field is filled."
)


def open_brief(
    prompt: str,
    exact_words: set[str],
    pal_scored: list[tuple[str, float, list[str], int]],
    typography: dict,
    navigations: dict,
    typography_override: str | None,
    nav_override: str | None,
    gloss: str | None = None,
) -> dict:
    for key, registry, label in ((typography_override, typography, "typography"), (nav_override, navigations, "navigation")):
        if key and key not in registry:
            raise ValueError(f"Unknown {label} '{key}'. Available: {', '.join(registry)}")
    is_utility = bool(exact_words & UTILITY_WORDS)
    return {
        "open": True,
        "prompt": prompt,
        "gloss": gloss,
        "confidence": "bespoke",
        "score": pal_scored[0][1],
        "matched_cues": [],
        "runners_up": [{"palette": k, "score": s, "cues": c} for k, s, c, _ in pal_scored if s > 0][:2],
        "bespoke_hint": OPEN_HINT,
        "posture": "Instrumental · Crisp/Quiet" if is_utility else None,
        "metaphor": None,
        "space": "Quiet Workbench" if is_utility else None,
        "palette_key": None,
        "palette": None,
        "typography_key": typography_override,
        "typography": typography.get(typography_override) if typography_override else None,
        "navigation_key": nav_override,
        "navigation": navigations.get(nav_override) if nav_override else None,
        "motion_key": None,
        "motion": None,
        "copy_cut": "Start silent; 2-6 word headline, 0 '// EYEBROW' tags, 0 hype buzzwords, single real-world noun naming.",
    }


def recommend_brief(
    prompt: str,
    palettes: dict,
    optics: dict,
    typography: dict,
    navigations: dict,
    palette_override: str | None = None,
    typography_override: str | None = None,
    nav_override: str | None = None,
    gloss: str | None = None,
) -> dict:
    exact_words = extract_words(f"{prompt} {gloss}" if gloss else prompt)
    syn_groups = expand_synonyms(exact_words)

    pal_scored = []
    for k, v in palettes.items():
        s, cues = score_entry(exact_words, syn_groups, k, v)
        # Keep deterministic fallback preference on sunlit for true zero-signal prompts
        tie_pref = 0 if k == "sunlit" else 1
        pal_scored.append((k, s, cues, tie_pref))
    pal_scored.sort(key=lambda item: (-item[1], item[3], item[0]))

    is_tool = bool(exact_words & UTILITY_WORDS) and not exact_words & EXPRESSIVE_WORDS
    if is_tool and not palette_override:
        tool_scored = [row for row in pal_scored if row[0] in TOOL_PALETTES]
        if tool_scored:
            tool_scored.sort(key=lambda item: (-item[1], TOOL_PALETTES.index(item[0])))
            pal_scored = tool_scored + [row for row in pal_scored if row[0] not in TOOL_PALETTES]

    top_key, top_score, top_cues, _ = pal_scored[0]
    if not palette_override and top_score < 1.8 and not is_tool:
        return open_brief(
            prompt, exact_words, pal_scored, typography, navigations, typography_override, nav_override, gloss
        )
    if palette_override:
        if palette_override not in palettes:
            raise ValueError(f"Unknown palette '{palette_override}'. Available: {', '.join(palettes)}")
        pal_key = palette_override
        confidence = "override"
        matched_cues = [palette_override]
    else:
        pal_key = top_key
        matched_cues = top_cues
        confidence = "high" if top_score >= 5.0 else "medium"
    pal = palettes[pal_key]

    runners_up = [
        {"palette": k, "score": s, "cues": cues}
        for k, s, cues, _ in pal_scored
        if k != pal_key and s > 0
    ][:2]

    if typography_override:
        if typography_override not in typography:
            raise ValueError(f"Unknown typography '{typography_override}'. Available: {', '.join(typography)}")
        typo_key = typography_override
    else:
        rec_typo = pal.get("recommended_typography")
        typo_scored = []
        for k, v in typography.items():
            s, _ = score_entry(exact_words, syn_groups, k, v)
            if k == rec_typo:
                s += 3.5
            typo_scored.append((k, s))
        typo_scored.sort(key=lambda item: (-item[1], item[0]))
        typo_key = typo_scored[0][0]
    typo = typography[typo_key]

    posture, is_utility_workspace = detect_posture(exact_words, typo)

    if nav_override:
        if nav_override not in navigations:
            raise ValueError(f"Unknown navigation '{nav_override}'. Available: {', '.join(navigations)}")
        nav_key = nav_override
    else:
        rec_nav = "quiet-rail" if is_utility_workspace else pal.get("recommended_nav")
        if is_utility_workspace and "quiet-rail" in navigations:
            rec_nav = None
        nav_scored = []
        for k, v in navigations.items():
            s, _ = score_entry(exact_words, syn_groups, k, v)
            if k == rec_nav:
                s += 3.8
            nav_scored.append((k, s))
        nav_scored.sort(key=lambda item: (-item[1], item[0]))
        nav_key = nav_scored[0][0]
        if is_utility_workspace and "quiet-rail" in navigations:
            nav_key = "quiet-rail"
        if not is_utility_workspace and not exact_words & EXPLORATORY_WORDS and "top-bar" in navigations:
            nav_key = "top-bar"
    nav = navigations[nav_key]

    space = "Quiet Workbench" if is_utility_workspace else pal.get("recommended_space", "Z-Plane Editorial Collage")
    if space in NOVELTY_SPACES and not exact_words & EXPLORATORY_WORDS:
        space = "Editorial Sections"
    motion_key = pal.get("recommended_motion", "porcelain")
    motion = optics[motion_key]

    bespoke_hint = None

    return {
        "open": False,
        "prompt": prompt,
        "gloss": gloss,
        "confidence": confidence,
        "score": top_score,
        "matched_cues": matched_cues,
        "runners_up": runners_up,
        "bespoke_hint": bespoke_hint,
        "posture": posture,
        "metaphor": pal.get("metaphor", pal["light"]),
        "space": space,
        "palette_key": pal_key,
        "palette": pal,
        "typography_key": typo_key,
        "typography": typo,
        "navigation_key": nav_key,
        "navigation": nav,
        "motion_key": motion_key,
        "motion": motion,
        "copy_cut": "Start silent; 2-6 word headline, 0 '// EYEBROW' tags, 0 hype buzzwords, single real-world noun naming.",
    }


def render_css_block(p: dict, t: dict, m: dict) -> str:
    d = p["dark"]
    pigment_lines = "\n".join(f"  --enamel-{k}: {v};" for k, v in p["pigments"].items())
    scheme_decl = "light dark" if p["scheme"] == "light" else "dark"

    lines = [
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
        pigment_lines,
        "",
        f"  --enamel-font-display: {t['display']};",
        f"  --enamel-font-body: {t['body']};",
        f"  --enamel-font-mono: {t['mono']};",
        f"  --enamel-display-tracking: {t['display_tracking']};",
        f"  --enamel-display-leading: {t['display_leading']};",
        f"  --enamel-body-size: {t['body_size']};",
        f"  --enamel-body-leading: {t['body_line_height']};",
        "",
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
    return "\n".join(lines)


def split_route(item: str) -> tuple[str, str]:
    scheme = re.search(r"[A-Za-z][\w+.-]*://", item)
    cut = item.rfind(":", 0, scheme.start()) if scheme else item.rfind(":")
    if cut <= 0:
        return item, item
    return item[:cut].strip(), item[cut + 1:].strip()


def looks_like_path(chunk: str) -> bool:
    return "/" in chunk or bool(re.search(r"\.\w{2,5}(?:[#?]|$)", chunk))


def parse_routes(raw: str | None) -> list[tuple[str, str]]:
    """Parse --routes 'Home:index.html, About:about.html' into (label, target) pairs.

    Split on commas; `\\,` keeps a literal comma. A piece with no colon that is not a path joins the
    next piece's label ("About, Us:about.html") or, at the end, the previous target ("x.com/a,b").
    The label ends at the last colon, or the colon before a URL scheme.
    """
    if not raw:
        return []
    chunks = [c.replace("\0", ",") for c in raw.replace("\\,", "\0").split(",")]
    items: list[str] = []
    carry = ""
    for i, chunk in enumerate(chunks):
        piece = (carry + "," + chunk) if carry else chunk
        carry = ""
        if ":" not in piece and not looks_like_path(piece.strip()):
            if i + 1 < len(chunks):
                carry = piece
                continue
            if items:
                items[-1] += "," + piece
                continue
        if piece.strip():
            items.append(piece)
    routes: list[tuple[str, str]] = []
    seen: set[str] = set()
    for item in items:
        label, target = split_route(item.strip())
        label = label.replace("`", "").strip()
        target = target.replace("`", "").strip()
        if not target or target in seen:
            continue
        seen.add(target)
        routes.append((label or target, target))
    return routes


def table_cell(text: str) -> str:
    return text.replace("|", "\\|")


def render_site_map(routes: list[tuple[str, str]] | None, source_url: str | None, workbench: bool = False) -> str:
    site_map_section = ""
    if routes or source_url:
        contract = "Shared rail + app header" if workbench else "Shared nav + full editorial footer"
        rows = "\n".join(f"| {table_cell(label)} | `{table_cell(target)}` | {contract} |" for label, target in (routes or []))
        source_line = f"- **Migration Source:** `{source_url}`\n" if source_url else ""
        table_block = (
            "\n| Route / Page | File / Path | Shell Contract |\n"
            "| --- | --- | --- |\n"
            f"{rows}\n"
            if rows
            else ""
        )
        site_map_section = (
            "\n---\n\n"
            "## Site Map & Shared Shell\n\n"
            f"{source_line}"
            + (
                "- **Shared Shell:** Unified `shell.css` tokens, one grouped navigation rail with `aria-current=\"page\"` (section headings past ~8 pages, a labelled Menu button on mobile), an app header with the signed-in context, and no marketing footer: at most one quiet line for version, legal and support links.\n"
                if workbench
                else "- **Shared Shell:** Unified `shell.css` tokens, active `aria-current=\"page\"` navigation (past ~6 pages, group links or move them to a side rail), accessible native `<dialog>` flows, and complete multi-column editorial footer.\n"
            )
            + "- **Zero Silent Drops:** Every live route, modal, form, and footer destination must resolve cleanly (0 broken links, 0 dead `#anchors`, 0 stub footers).\n"
            + table_block
        )

    return site_map_section


def render_enamel_md(
    b: dict,
    routes: list[tuple[str, str]] | None = None,
    source_url: str | None = None,
) -> str:
    if b.get("open"):
        return render_open_enamel_md(b, render_site_map(routes, source_url, b.get('space') == 'Quiet Workbench'))
    p = b["palette"]
    t = b["typography"]
    n = b["navigation"]
    m = b["motion"]
    css_block = render_css_block(p, t, m)
    bespoke_note = f"\n> **Bespoke Guidance:** {b['bespoke_hint']}\n" if b["bespoke_hint"] else ""
    site_map_section = render_site_map(routes, source_url, b.get('space') == 'Quiet Workbench')

    return f"""# ENAMEL.md — Project Design Memory

> Persistent design contract generated by Enamel's `brief.py`.
> Read this file before modifying UI so every session stays true to the brief without drifting into AI slop.
>
> `enamel-meta: palette={b['palette_key']} typography={b['typography_key']} navigation={b['navigation_key']} motion={b['motion_key']} utility_css={'true' if b.get('utility_css') else 'false'}`
{bespoke_note}
## 5-Line Creative Brief

- **Subject:** {clean_subject(b['prompt'])}
{gloss_line(b)}- **Posture:** {b['posture']}
- **Physical Metaphor:** {b['metaphor']}
- **Spatial Architecture:** {b['space']} (see `references/space.md` — never fall back to stacked rectangular card grids)
- **Light & Pigment:** `{b['palette_key']}` — {p['light']}
- **Copy Cut:** {b['copy_cut']}

---

## Unified Tokens (`{p['name']}` · `{t['name']}` · `{m['material']}`)

> **Role Guardrail:** Use `--enamel-anchor` for buttons, links, and readable colored text on `--enamel-ground`. Use `--enamel-accent` strictly as a solid surface/switch fill paired with `--enamel-on-accent` text.

```css
{css_block}
```

---

## Typography (`{t['name']}` · `{b['typography_key']}`)

- **Display:** `{t['display']}` (weight `{t['display_weight']}`, tracking `{t['display_tracking']}`, leading `{t['display_leading']}`, `font-optical-sizing: auto`)
- **Body:** `{t['body']}` (`{t['body_size']}`, line-height `{t['body_line_height']}`, measure `<= 62ch`)
- **Mono / Coordinates:** `{t['mono']}` (`font-variant-numeric: tabular-nums`)
- **Optical Note:** {t['optical_note']}
- **Dark-Mode Note:** {t['dark_weight_note']}
- **Google Fonts:** `{t['google_fonts']}`

---

## Floating Navigation (`{n['name']}` · `{b['navigation_key']}`)

- **Anchor:** {n['anchor']}
- **Material:** {n['material']}
- **Mobile Collapse (< 860px):** {n['mobile_collapse']}
- **ARIA & Keyboard:** {n['aria_contract']}

---

## Material Motion & Optics (`{m['material']}`)

- **Curves:** enter `{m['ease_enter']}` · exit `{m['ease_exit']}`
- **Durations:** controls `{m['dur_control']}` · spatial `{m['dur_spatial']}` · atmosphere `{m['dur_atmosphere']}`
- **Feel:** {m['feel']}
- **Guardrails:** Never use `transition: all`, never scale in from `scale(0)`, gate hover transforms with `@media (hover: hover) and (pointer: fine)`, keep `>= 44x44px` tap targets, provide `:focus-visible` rings, and honor `@media (prefers-reduced-motion: reduce)` + `@media (prefers-contrast: more)`.{site_map_section}

---

## Verification Gate

Run from the project root. `<enamel>` is the folder of the installed `enamel` skill (on the machine that wrote this brief: `{enamel_dir_hint()}`).

```bash
python3 <enamel>/scripts/brief.py --check ./ENAMEL.md
python3 <enamel>/scripts/audit.py . --brief ./ENAMEL.md --strict
```
"""


def render_open_enamel_md(b: dict, site_map_section: str) -> str:
    t = b["typography"]
    n = b["navigation"]
    typo_key = b["typography_key"] or "custom"
    nav_key = b["navigation_key"] or "custom"
    display = t["display"] if t else "TODO(enamel)"
    body = t["body"] if t else "TODO(enamel)"
    mono = t["mono"] if t else "TODO(enamel)"
    nav_line = f"`{n['name']}` ({nav_key}): {n['anchor']}" if n else "TODO(enamel): how people move between pages, sized to the site (a plain top bar is fine)"
    nearest = ", ".join(f"`{r['palette']}`" for r in b["runners_up"]) or "none"
    return f"""# ENAMEL.md — Project Design Memory

> Persistent design contract generated by Enamel's `brief.py`.
> Read this file before modifying UI so every session stays true to the brief without drifting into AI slop.
>
> `enamel-meta: palette=custom typography={typo_key} navigation={nav_key} motion=custom utility_css={'true' if b.get('utility_css') else 'false'}`

> **Open Brief:** {b['bespoke_hint']}

## 5-Line Creative Brief

- **Subject:** {clean_subject(b['prompt'])}
{gloss_line(b)}- **Audience & Job:** TODO(enamel): who arrives, and what they need to do or find
- **Posture:** {b['posture'] or 'TODO(enamel): Expressive or Instrumental · Sculptural/Tactile or Crisp/Quiet, from the audience'}
- **Reference World:** TODO(enamel): a real place, object, or document this audience already trusts
- **Spatial Architecture:** {b['space'] or 'TODO(enamel): Editorial Sections or Quiet Workbench unless the subject is something people come to explore (see references/space.md)'}
- **Copy Cut:** {b['copy_cut']}

Nearest registry palettes (reference only, not chosen): {nearest}

---

## Unified Tokens

> Pick colors from the reference world, not from the registry. Keep body text at or above 4.5:1 contrast on its ground.

```css
:root {{
  --enamel-ground: TODO(enamel);
  --enamel-paper: TODO(enamel);
  --enamel-ink: TODO(enamel);
  --enamel-muted: TODO(enamel);
  --enamel-hairline: TODO(enamel);
  --enamel-anchor: TODO(enamel);
  --enamel-on-anchor: TODO(enamel);
  --enamel-accent: TODO(enamel);
  --enamel-on-accent: TODO(enamel);

  --enamel-font-display: {display};
  --enamel-font-body: {body};
  --enamel-font-mono: {mono};
}}
```

---

## Navigation

- {nav_line}

---

## Motion

- **Curves & durations:** TODO(enamel): quick and quiet for tools, slower only where it means something
- **Guardrails:** Never use `transition: all`, never scale in from `scale(0)`, gate hover transforms with `@media (hover: hover) and (pointer: fine)`, keep `>= 44x44px` tap targets, provide `:focus-visible` rings, and honor `@media (prefers-reduced-motion: reduce)`.{site_map_section}

---

## Verification Gate

Run from the project root. `<enamel>` is the folder of the installed `enamel` skill (on the machine that wrote this brief: `{enamel_dir_hint()}`).

```bash
python3 <enamel>/scripts/brief.py --check ./ENAMEL.md
python3 <enamel>/scripts/audit.py . --brief ./ENAMEL.md --strict
```
"""


BRIEF_CONTRAST_PAIRS = [
    ("ink", "ground"),
    ("ink", "paper"),
    ("muted", "ground"),
    ("muted", "paper"),
    ("anchor", "ground"),
    ("anchor", "paper"),
    ("on-anchor", "anchor"),
    ("on-accent", "accent"),
]


def brief_contrast_errors(text: str) -> list[str]:
    from audit import contrast_ratio

    tokens = {m.group(1): m.group(2).lower() for m in re.finditer(r"--enamel-([a-z-]+)\s*:\s*(#[0-9a-fA-F]{6})\b", text)}
    errors = []
    for fg, bg in BRIEF_CONTRAST_PAIRS:
        if fg in tokens and bg in tokens:
            ratio = contrast_ratio(tokens[fg], tokens[bg])
            if ratio < 4.5:
                errors.append(f"--enamel-{fg} {tokens[fg]} on --enamel-{bg} {tokens[bg]} is {ratio:.2f}:1; WCAG 2.2 AA text needs 4.5:1")
    return errors


def check_enamel_md(
    path: Path,
    palettes: dict,
    typography: dict,
    navigations: dict,
    optics: dict | None = None,
    routes: bool = True,
) -> int:
    if optics is None:
        optics = load_registries()[1]
    if not path.is_file():
        print(f"Error: {path} not found.", file=sys.stderr)
        return 2
    text = read_text_any(path)
    meta = parse_meta(text)
    if meta is None:
        print(f"Warning: {path} is missing an `enamel-meta:` header line.", file=sys.stderr)
        return 1
    missing = [k for k in ("palette", "typography", "navigation", "motion") if k not in meta]
    if missing:
        print(f"ENAMEL.md error: the enamel-meta line is missing {', '.join(k + '=' for k in missing)}", file=sys.stderr)
        return 1
    pal_k, typ_k, nav_k, mot_k = meta["palette"], meta["typography"], meta["navigation"], meta["motion"]
    errors: list[str] = []
    if "utility_css" in meta and meta["utility_css"] not in ("true", "false"):
        errors.append(f"utility_css must be true or false, not '{meta['utility_css']}'")
    if mot_k != "custom" and mot_k not in optics:
        errors.append(f"Unknown motion '{mot_k}'")
    if "## 5-Line Creative Brief" not in text:
        errors.append("Missing the '## 5-Line Creative Brief' section")
    if pal_k != "custom" and pal_k not in palettes:
        errors.append(f"Unknown palette '{pal_k}'")
    if typ_k != "custom" and typ_k not in typography:
        errors.append(f"Unknown typography '{typ_k}'")
    if nav_k != "custom" and nav_k not in navigations:
        errors.append(f"Unknown navigation '{nav_k}'")
    todos = len(re.findall(r"TODO\(enamel\)", text)) + len(LEGACY_TODO_RE.findall(text))
    if todos:
        errors.append(f"Open brief still has {todos} TODO field(s); fill them from the subject")
    else:
        errors.extend(brief_contrast_errors(text))

    # Verify any local HTML route files declared in `## Site Map & Shared Shell`
    site_map_match = re.search(r"## Site Map & Shared Shell\b(.*?)(?:\n## |\Z)", text, flags=re.S)
    verified_routes = 0
    if site_map_match and routes:
        for row_target in re.findall(r"^\|\s*(?:[^|\\]|\\.)+\|\s*`([^`]+)`\s*\|", site_map_match.group(1), flags=re.M):
            clean = row_target.replace("\\|", "|").split("#", 1)[0].split("?", 1)[0].strip()
            if clean.lower().endswith((".html", ".htm")) and not re.match(r"^(?:https?:|/|#)", clean):
                verified_routes += 1
                if not (path.parent / clean).is_file():
                    errors.append(f"Declared route file '{clean}' not found next to {path.name}")

    if errors:
        for err in errors:
            print(f"ENAMEL.md error: {err}", file=sys.stderr)
        return 1
    route_note = f" · routes={verified_routes} verified" if verified_routes else ""
    print(f"ENAMEL.md valid: palette={pal_k} · typography={typ_k} · navigation={nav_k} · motion={mot_k}{route_note}")
    return 0


def render_terminal(b: dict) -> str:
    if b.get("open"):
        nearest = ", ".join(r["palette"] for r in b["runners_up"]) or "none"
        return "\n".join([
            f"Enamel Creative Brief — \"{b['prompt']}\"",
            f"Confidence: open (score {b['score']} · no registry preset fits)",
            "-" * 68,
            f"Posture:        {b['posture'] or 'derive from the audience'}",
            f"Space:          {b['space'] or 'derive from the audience'}",
            "Palette & Type: derive from the subject (no preset chosen)",
            f"Nearest:        {nearest} (reference only)",
            f"\n{b['bespoke_hint']}",
            "\nTip: pass --write ./ENAMEL.md, fill every TODO(enamel) marker, then run --check.",
        ])
    p = b["palette"]
    t = b["typography"]
    n = b["navigation"]
    m = b["motion"]
    cues = ", ".join(b["matched_cues"]) if b["matched_cues"] else "none (bespoke)"
    lines = [
        f"Enamel Creative Brief — \"{b['prompt']}\"",
        f"Confidence: {b['confidence']} (score {b['score']} · cues: {cues})",
        "-" * 68,
        f"1. Posture:     {b['posture']}",
        f"2. Metaphor:    {b['metaphor']}",
        f"3. Space:       {b['space']}",
        f"4. Light:       {p['name']} ({b['palette_key']}, {p['scheme']}) — ground {p['ground']} · ink {p['ink']} · anchor {p['anchor']} · accent {p['accent']}",
        f"5. Copy Cut:    {b['copy_cut']}",
        "",
        f"Typography:     {t['name']} ({b['typography_key']}) — {t['display'].split(',')[0]} / {t['body'].split(',')[0]}",
        f"Floating Nav:   {n['name']} ({b['navigation_key']}) — {n['anchor']}",
        f"Material:       {m['material']} — {m['ease_enter']} ({m['dur_control']} / {m['dur_spatial']})",
    ]
    if b["runners_up"]:
        alts = " | ".join(f"{r['palette']} ({r['score']})" for r in b["runners_up"])
        lines.append(f"Runners-up:     {alts}")
    if b["bespoke_hint"]:
        lines.append(f"\nBespoke Hint:   {b['bespoke_hint']}")
    lines.append("\nTip: pass --write ./ENAMEL.md to save persistent project design memory.")
    return "\n".join(lines)


def main() -> int:
    use_safe_console()
    parser = argparse.ArgumentParser(description="Generate an Enamel 5-Line Creative Brief and persistent ENAMEL.md.")
    parser.add_argument("prompt", nargs="?", help="Plain-language project or design request")
    parser.add_argument("--gloss", help="Short English gloss of a non-English prompt; scored with the prompt, which stays the Subject")
    parser.add_argument("--palette", help="Override starter palette key")
    parser.add_argument("--typography", help="Override typography pairing key")
    parser.add_argument("--nav", help="Override floating navigation key")
    parser.add_argument("--routes", help="Comma-separated 'Label:path' site map for multi-page projects/migrations")
    parser.add_argument("--source-url", help="Optional source URL when migrating an existing website")
    parser.add_argument("--write", metavar="PATH", help="Write persistent ENAMEL.md memory file to PATH")
    parser.add_argument("--force", action="store_true", help="With --write, replace an existing file (the old one is kept as <file>.bak)")
    parser.add_argument("--check", metavar="PATH", help="Validate an existing ENAMEL.md file against registries")
    parser.add_argument("--brief-only", action="store_true", help="With --check, skip the site-map file check (use before the pages exist)")
    parser.add_argument("--utility-css", action="store_true", help="Record that this project styles with utility classes (Tailwind); the auditor then skips the utility-wall rule")
    parser.add_argument("--json", action="store_true", help="Emit full recommendation as JSON")
    parser.add_argument("--list", action="store_true", help="List all palettes, typography pairings, and nav paradigms")
    args = parser.parse_args()

    palettes, optics, typography, navigations = load_registries()

    if args.check:
        return check_enamel_md(Path(args.check), palettes, typography, navigations, optics, routes=not args.brief_only)

    if args.list:
        print(f"Palettes ({len(palettes)} WCAG/OKLCH verified):")
        for k, v in palettes.items():
            print(f"  - {k:11s} ({v['scheme']:5s}) {v['ground']} / {v['anchor']} — {v['light']}")
        print(f"\nTypography Pairings ({len(typography)} curated):")
        for k, v in typography.items():
            print(f"  - {k:23s} ({v['posture']}) — {v['display'].split(',')[0]} + {v['body'].split(',')[0]}")
        print(f"\nFloating Navigation Paradigms ({len(navigations)}):")
        for k, v in navigations.items():
            print(f"  - {k:18s} — {v['anchor']}")
        return 0

    if not args.prompt:
        parser.error("Provide a plain-language prompt, --check PATH, or --list.")

    try:
        brief = recommend_brief(
            args.prompt,
            palettes,
            optics,
            typography,
            navigations,
            palette_override=args.palette,
            typography_override=args.typography,
            nav_override=args.nav,
            gloss=args.gloss,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if not args.gloss and mostly_non_latin(args.prompt):
        print(
            "Note: matching is English-only. Re-run with --gloss \"<short English description>\" "
            "so a preset can match; the original text stays the Subject.",
            file=sys.stderr,
        )
    brief["utility_css"] = args.utility_css
    routes = parse_routes(args.routes)
    if args.write:
        out_path = Path(args.write)
        if out_path.exists():
            if not args.force:
                print(
                    f"Error: {out_path} already exists; load and honor it instead. "
                    "Pass --force only if the user wants a fresh brief (the old one is kept as a .bak copy).",
                    file=sys.stderr,
                )
                return 1
            backup = out_path.with_name(out_path.name + ".bak")
            backup.write_bytes(out_path.read_bytes())
            print(f"Kept the previous brief as {backup}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(render_enamel_md(brief, routes=routes, source_url=args.source_url), encoding="utf-8")
        print(f"Wrote persistent Enamel design memory to {out_path}")

    if args.json:
        print(json.dumps(brief, indent=2))
    else:
        print(render_terminal(brief))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
