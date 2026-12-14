#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
AUDIT="skills/enamel/scripts/audit.py"
BRIEF="skills/enamel/scripts/brief.py"
ADAPTERS="skills/enamel/adapters"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

step() { printf '\n==> %s\n' "$*"; }

step "Python $("$PY" -c 'import sys; print(sys.version.split()[0])')"

step "Unit tests & trigger evals"
"$PY" -m unittest discover -s tests -v

step "Palettes (WCAG 2.2 AA + OKLCH)"
"$PY" "$AUDIT" --check-palettes

step "Showcase, worlds, benchmark & live study (strict web)"
"$PY" "$BRIEF" --check docs/ENAMEL.md
"$PY" "$AUDIT" docs/index.html --mode web --strict
"$PY" "$AUDIT" docs/slop.html --mode web --strict
"$PY" "$AUDIT" docs/worlds/ --mode web --strict
"$PY" "$AUDIT" docs/benchmark/after.html --baseline docs/benchmark/before-audit.json --mode web --strict
"$PY" "$BRIEF" --check docs/studies/smart-email-nexus/ENAMEL.md
"$PY" "$AUDIT" docs/studies/smart-email-nexus/ --brief docs/studies/smart-email-nexus/ENAMEL.md --mode web --strict

step "Native adapter examples (strict native)"
"$PY" "$AUDIT" "$ADAPTERS/examples/" --mode native --strict

step "brief.py, harness exporter & token compiler smoke test"
"$PY" "$BRIEF" "Himalayan alpine cloud tea house" --write "$OUT/brief.md"
"$PY" "$BRIEF" --check "$OUT/brief.md"
"$PY" "$ADAPTERS/export_harness.py" --targets all --from-brief "$OUT/brief.md" --out "$OUT/harness"
"$PY" "$ADAPTERS/compile_tokens.py" --from-brief "$OUT/brief.md" --targets css design-md compose swiftui flutter rn --out "$OUT/from_brief"
"$PY" "$AUDIT" "$OUT/from_brief" --strict

step "Every palette compiles to all targets and audits clean"
for palette in $("$PY" -c 'import json; print(" ".join(json.load(open("skills/enamel/data/palettes.json"))["palettes"]))'); do
  "$PY" "$ADAPTERS/compile_tokens.py" --palette "$palette" --targets css design-md compose swiftui flutter rn --out "$OUT/$palette"
  "$PY" "$BRIEF" "palette check" --palette "$palette" --write "$OUT/$palette/ENAMEL.md" >/dev/null
  printf '\n- **House look:** compiled palette specimen\n' >> "$OUT/$palette/ENAMEL.md"
  "$PY" "$AUDIT" "$OUT/$palette" --strict
done

step "All checks passed"
