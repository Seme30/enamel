#!/usr/bin/env python3
"""Export Enamel design rules to any coding-agent harness (zero dependencies).

Generates native rule files for Cursor, GitHub Copilot, Windsurf, Cline,
OpenAI Codex (AGENTS.md), and an optional Claude Code PostToolUse auto-audit hook.

Safety & portability guarantees:
  - Shared single-file targets (AGENTS.md, .github/copilot-instructions.md,
    .windsurfrules, .clinerules) are updated non-destructively via idempotent
    `<!-- enamel:start -->` / `<!-- enamel:end -->` markers unless --overwrite is passed.
  - Generated Claude Code hooks never bake local machine paths by default; they
    discover audit.py portably via $ENAMEL_AUDIT_SCRIPT, project skill dirs, or ~/.claude / ~/.agents.

Examples:
    python3 skills/enamel/adapters/export_harness.py --targets cursor copilot --out ./my-app
    python3 skills/enamel/adapters/export_harness.py --targets all --from-brief ./ENAMEL.md --out ./my-app
    python3 skills/enamel/adapters/export_harness.py --targets claude-hook --out ./my-app
"""

from __future__ import annotations

import argparse
import json
import re
import stat
import sys
from pathlib import Path

ALL_TARGETS = ("cursor", "copilot", "windsurf", "cline", "codex", "claude-hook")
START_MARKER = "<!-- enamel:start -->"
END_MARKER = "<!-- enamel:end -->"
MARKER_BLOCK_RE = re.compile(
    re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
    re.S,
)

CORE_RULES_BODY = """# Enamel — Unconstrained Human-First Design Craft

Follow these rules whenever designing, building, or refactoring websites, components, or mobile UI.
Do not apply them to backend APIs, database migrations, DevOps, or non-UI logic.

## 1. Persistent Project Memory (`ENAMEL.md`)
- If `ENAMEL.md` exists at the repository root, load and honor its palette, typography, floating navigation, and motion contract.
- Honor its `utility_css` setting: handwritten CSS when `false` (the default); tidy Tailwind built on the brief's tokens when `true`.
- For new work, define a 5-Line Creative Brief (Posture, Physical Metaphor, Spatial Architecture, Light & Pigment, Copy Cut) before writing UI code.

## 2. Unconstrained Space & Floating Navigation
- Never default to stacked horizontal marketing stripes or identical 3-column card grids.
- Treat the viewport as a physical room, studio table, or horizon using Z-depth, overlap, asymmetric negative space (45–60% calm ground), and floating/non-topbar navigation (`floating-pebbles`, `orbital-compass`, `margin-spine`, `botanical-dock`, `quiet-rail`, `corten-louvers`, `depth-wire`, `catenary-pennants`).
- Collapse freeform desktop spaces cleanly into uncluttered touch stacks below `860px`; use `100svh`/`100dvh` and `env(safe-area-inset-bottom)`.

## 3. Mineral Daylight Pigment & Sculptural Light
- Follow the 60 / 25 / 12 / 3 proportion law (60% warm ground, 25% mineral pigment, 12% deep ink & anchor, 3% sunlit specular glint).
- Banned: `background-clip: text` gradient headlines, electric purple/cyan/pink neon gradients, high-opacity chromatic laser glow shadows, and pure `#000000` void canvases.
- Use `--enamel-anchor` for buttons and readable colored text (`>= 4.5:1` WCAG AA); reserve `--enamel-accent` strictly for solid fills paired with `--enamel-on-accent`.

## 4. Physical-Imprint Typography & Material Motion
- Never use unstyled `Inter`, `Roboto`, `Poppins`, or `Arial` for expressive display headlines. Pair expressive serif/grotesk display type (`-0.025em` to `-0.04em` tracking, `0.86–0.96` leading) with clean body prose (`<= 62ch`) and `tabular-nums` for real measurements.
- Never use `transition: all` or reveal elements from `scale(0)` (use `scale(0.95–0.97)` + `opacity: 0`).
- Gate hover lifts behind `@media (hover: hover) and (pointer: fine)`, provide clear `:focus-visible` outlines, keep `>= 44x44px` tap targets, and always ship `@media (prefers-reduced-motion: reduce)`.

## 5. Mute-Button Copy & Pre-AI Naming
- Start silent, earn every word. Delete decorative `// EYEBROW` labels, ALL-CAPS hype pills, helper subtitles under obvious buttons, and AI marketing buzzwords (`effortlessly`, `supercharge`, `elevate`, `seamless workflow`).
- Name products and themes with single grounded real-world nouns—never `[Vibe]+[Tech]` compounds (`LuminaFlow`, `AuraUI`, `NexusKit`).

## 6. Verification Gate
- Run Enamel's zero-dependency auditor (`audit.py`) and inspect desktop (`1440x900`) + mobile (`390x844`) views before shipping (max 2 bounded visual QA passes).
"""


def read_text_any(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    return raw.decode("utf-8-sig", errors="replace")


def use_safe_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")


def build_rules_markdown(brief_excerpt: str | None = None) -> str:
    if not brief_excerpt:
        return CORE_RULES_BODY.strip() + "\n"
    return (
        CORE_RULES_BODY.strip()
        + "\n\n---\n\n## Active Project Brief (Synced from `ENAMEL.md`)\n\n"
        + brief_excerpt.strip()
        + "\n"
    )


def render_cursor_mdc(body: str) -> str:
    return (
        "---\n"
        'description: "Enamel human-first design craft: unconstrained space, mineral daylight pigment, non-slop typography, material motion, and mute-button copy."\n'
        "globs: **/*.html, **/*.css, **/*.scss, **/*.tsx, **/*.jsx, **/*.vue, **/*.svelte, **/*.kt, **/*.swift, **/*.dart\n"
        "alwaysApply: false\n"
        "---\n\n"
        + body
    )


def merge_marked_section(existing_text: str | None, body: str, overwrite: bool = False) -> str:
    marked = f"{START_MARKER}\n{body.strip()}\n{END_MARKER}\n"
    if overwrite or not existing_text:
        return marked
    if MARKER_BLOCK_RE.search(existing_text):
        return MARKER_BLOCK_RE.sub(lambda _: marked.rstrip("\n"), existing_text, count=1)
    sep = "\n\n" if not existing_text.endswith("\n\n") else ""
    base = existing_text.rstrip("\n")
    return f"{base}{sep}{marked}"


def render_claude_hook_script(explicit_audit_script: str | None = None) -> str:
    explicit_literal = repr(explicit_audit_script) if explicit_audit_script else "None"
    return f"""#!/usr/bin/env python3
\"\"\"Claude Code PostToolUse hook — runs Enamel audit.py on edited UI files only.

Portable, safe, non-blocking, zero external dependencies, and bounded by a 4-second timeout.
Exits 0 immediately for non-UI files, malformed payloads, or missing audit.py.
\"\"\"

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

UI_EXTS = {{".css", ".scss", ".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte", ".kt", ".swift", ".dart"}}
EXPLICIT_AUDIT = {explicit_literal}


def resolve_audit_script(project_root: Path) -> Path | None:
    candidates: list[Path] = []
    env_override = os.environ.get("ENAMEL_AUDIT_SCRIPT")
    if env_override:
        candidates.append(Path(env_override))
    candidates.extend(
        [
            project_root / "skills" / "enamel" / "scripts" / "audit.py",
            project_root / ".claude" / "skills" / "enamel" / "scripts" / "audit.py",
            project_root / ".agents" / "skills" / "enamel" / "scripts" / "audit.py",
            Path.home() / ".claude" / "skills" / "enamel" / "scripts" / "audit.py",
            Path.home() / ".agents" / "skills" / "enamel" / "scripts" / "audit.py",
        ]
    )
    if EXPLICIT_AUDIT:
        candidates.append(Path(EXPLICIT_AUDIT))
    for cand in candidates:
        try:
            if cand.is_file():
                return cand.resolve()
        except OSError:
            continue
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0

    if not isinstance(payload, dict):
        return 0

    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0

    raw_path = tool_input.get("file_path") or tool_input.get("path")
    if not raw_path or not isinstance(raw_path, str):
        return 0

    raw_cwd = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or str(Path.cwd())
    try:
        project_root = Path(raw_cwd).resolve()
        candidate = Path(raw_path)
        target = candidate.resolve() if candidate.is_absolute() else (project_root / candidate).resolve()
    except OSError:
        return 0

    # Stay contained inside the active project root and audit UI source files only
    if target != project_root and project_root not in target.parents:
        return 0
    if target.suffix.lower() not in UI_EXTS or not target.is_file():
        return 0

    audit_script = resolve_audit_script(project_root)
    if audit_script is None:
        return 0

    try:
        proc = subprocess.run(
            [sys.executable, str(audit_script), str(target), "--mode", "auto", "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=4,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return 0

    try:
        report = json.loads(proc.stdout)
    except ValueError:
        return 0

    if not isinstance(report, dict):
        return 0
    findings = report.get("findings") or []
    if not findings:
        return 0

    top = findings[:5]
    lines = [
        f"Enamel audit caught {{len(findings)}} finding(s) in {{target.name}} "
        f"(Craft Score {{report.get('score', '?')}}/100 · {{report.get('grade', '')}}):"
    ]
    for item in top:
        hint = f" -> {{item['fix']}}" if item.get("fix") else ""
        lines.append(f"- L{{item['line']}} [{{item['rule']}}] ({{item['severity']}}): {{item['message']}}{{hint}}")
    if len(findings) > len(top):
        lines.append(f"- ...and {{len(findings) - len(top)}} more. Run `audit.py {{target}}` for full report.")

    response = {{
        "hookSpecificOutput": {{
            "hookEventName": "PostToolUse",
            "additionalContext": "\\n".join(lines),
        }}
    }}
    print(json.dumps(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""


def merge_claude_settings(settings_path: Path, hook_cmd: str) -> dict:
    existing: dict = {}
    if settings_path.is_file():
        try:
            loaded = json.loads(settings_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing = loaded
        except (ValueError, OSError):
            existing = {}

    hooks = existing.get("hooks")
    if not isinstance(hooks, dict):
        hooks = {}
        existing["hooks"] = hooks

    post_list = hooks.get("PostToolUse")
    if not isinstance(post_list, list):
        post_list = []
        hooks["PostToolUse"] = post_list

    new_hook_obj = {
        "type": "command",
        "command": hook_cmd,
        "timeout": 5,
    }

    updated = False
    for entry in post_list:
        if not isinstance(entry, dict):
            continue
        entry_hooks = entry.get("hooks")
        if not isinstance(entry_hooks, list):
            continue
        for idx, h in enumerate(entry_hooks):
            if isinstance(h, dict) and "enamel_audit_hook.py" in str(h.get("command", "")):
                entry["matcher"] = "Edit|Write|MultiEdit"
                entry_hooks[idx] = new_hook_obj
                updated = True
                break
        if updated:
            break

    if not updated:
        post_list.append(
            {
                "matcher": "Edit|Write|MultiEdit",
                "hooks": [new_hook_obj],
            }
        )
    return existing


def export_targets(
    out_dir: Path,
    targets: list[str],
    brief_path: Path | None = None,
    audit_script: str | None = None,
    overwrite: bool = False,
) -> list[Path]:
    brief_excerpt: str | None = None
    if brief_path is not None:
        if not brief_path.is_file():
            raise FileNotFoundError(f"Brief file not found: {brief_path}")
        brief_excerpt = read_text_any(brief_path)

    body = build_rules_markdown(brief_excerpt)
    written: list[Path] = []

    shared_targets = {
        "copilot": out_dir / ".github" / "copilot-instructions.md",
        "windsurf": out_dir / ".windsurfrules",
        "cline": out_dir / ".clinerules",
        "codex": out_dir / "AGENTS.md",
    }

    for target in targets:
        if target == "cursor":
            dest = out_dir / ".cursor" / "rules" / "enamel.mdc"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(render_cursor_mdc(body), encoding="utf-8")
            written.append(dest)
        elif target == "claude-hook":
            hook_path = out_dir / ".claude" / "hooks" / "enamel_audit_hook.py"
            hook_path.parent.mkdir(parents=True, exist_ok=True)
            hook_path.write_text(render_claude_hook_script(audit_script), encoding="utf-8")
            hook_path.chmod(hook_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            written.append(hook_path)

            settings_path = out_dir / ".claude" / "settings.json"
            settings_path.parent.mkdir(parents=True, exist_ok=True)
            hook_cmd = 'python3 "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/enamel_audit_hook.py"'
            merged = merge_claude_settings(settings_path, hook_cmd)
            settings_path.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
            written.append(settings_path)
        else:
            dest = shared_targets[target]
            dest.parent.mkdir(parents=True, exist_ok=True)
            existing = dest.read_text(encoding="utf-8") if dest.is_file() else None
            merged_md = merge_marked_section(existing, body, overwrite=overwrite)
            dest.write_text(merged_md, encoding="utf-8")
            written.append(dest)

    return written


def main() -> int:
    use_safe_console()
    parser = argparse.ArgumentParser(description="Export Enamel craft rules for Cursor, Copilot, Windsurf, Cline, Codex, and Claude Code hooks.")
    parser.add_argument(
        "--targets",
        nargs="+",
        choices=(*ALL_TARGETS, "all"),
        default=["cursor", "copilot"],
        help="Harness targets to export (or 'all')",
    )
    parser.add_argument("--from-brief", metavar="PATH", help="Optional ENAMEL.md project brief to embed in exported rules")
    parser.add_argument(
        "--audit-script",
        default=None,
        help="Optional explicit fallback path to audit.py (omitted by default for cross-machine portability)",
    )
    parser.add_argument("--overwrite", action="store_true", help="Overwrite shared instruction files instead of merging via markers")
    parser.add_argument("--out", default=".", help="Target project root directory")
    args = parser.parse_args()

    selected = list(ALL_TARGETS) if "all" in args.targets else list(dict.fromkeys(args.targets))
    brief_path = Path(args.from_brief) if args.from_brief else None

    try:
        written = export_targets(
            Path(args.out),
            selected,
            brief_path=brief_path,
            audit_script=args.audit_script,
            overwrite=args.overwrite,
        )
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    for path in written:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
