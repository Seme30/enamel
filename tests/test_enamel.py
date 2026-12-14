#!/usr/bin/env python3
"""Zero-dependency unit test suite for Enamel scripts, registries, manifests, and evals.

Run from repository root:
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "skills" / "enamel" / "scripts"
ADAPTERS_DIR = ROOT / "skills" / "enamel" / "adapters"
DATA_DIR = ROOT / "skills" / "enamel" / "data"
EVALS_PATH = ROOT / "evals" / "trigger-evals.json"
BEFORE_AFTER_PATH = ROOT / "skills" / "enamel" / "examples" / "before-after.html"

sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(ADAPTERS_DIR))

import audit  # noqa: E402
import brief  # noqa: E402
import compile_tokens  # noqa: E402
import export_harness  # noqa: E402


class TestAuditEngine(unittest.TestCase):
    def _scan_snippet(self, content: str, filename: str = "sample.html", mode: str = "web") -> list[audit.Finding]:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / filename
            p.write_text(content, encoding="utf-8")
            return audit.scan_file(p, Path(tmp), mode)

    def test_palettes_pass_wcag_and_oklch(self) -> None:
        findings = audit.check_palettes(DATA_DIR / "palettes.json")
        self.assertEqual(findings, [], f"Palette failures: {findings}")

    def test_gradient_text_and_neon_gradients_v3_and_v4(self) -> None:
        css = """
        .hero h1 {
          background: linear-gradient(90deg, #a855f7, #06b6d4);
          -webkit-background-clip: text;
        }
        <div class="bg-linear-to-r from-purple-500 to-cyan-400">Hi</div>
        @media (prefers-reduced-motion: reduce) {}
        """
        rules = {f.rule for f in self._scan_snippet(css, "hero.html")}
        self.assertIn("gradient-text", rules)
        self.assertIn("synthetic-neon-gradient", rules)
        self.assertIn("oklch-electric-neon", rules)

    def test_chromatic_glow_rgba_and_css_color4_vs_warm_umber(self) -> None:
        bad = """
        .laser1 { box-shadow: 0 0 28px rgba(124, 58, 237, 0.65); }
        .laser2 { box-shadow: 0 0 32px rgb(6 182 212 / 55%); }
        """
        bad_findings = self._scan_snippet(bad, "glow.css")
        self.assertEqual([f.rule for f in bad_findings].count("chromatic-glow-shadow"), 2)

        good = """
        .warm { box-shadow: 0 0 24px rgba(42, 30, 18, 0.14); }
        .ambient { box-shadow: 0 20px 40px -18px rgba(34, 24, 14, 0.24); }
        """
        self.assertEqual(self._scan_snippet(good, "warm.css"), [])

    def test_porcelain_sheen_and_mineral_cobalt_pass_cleanly(self) -> None:
        css = """
        :root {
          --enamel-ground: #fbf6ec;
          --enamel-anchor: #1e4282;
          --enamel-font-display: "Fraunces", Georgia, serif;
        }
        .piece {
          background: radial-gradient(circle at 28% 22%, rgba(255, 253, 248, 0.48), transparent 58%), #1e4282;
          box-shadow: 0 20px 40px -18px rgba(34, 24, 14, 0.22);
          transition: transform 160ms cubic-bezier(0.22, 1, 0.36, 1);
        }
        .piece:focus-visible { outline: 2px solid #1e4282; outline-offset: 3px; }
        @media (prefers-reduced-motion: reduce) { .piece { transition: opacity 150ms ease; } }
        """
        self.assertEqual(self._scan_snippet(css, "clean.css"), [])

    def test_motion_type_void_black_and_local_outline_rules(self) -> None:
        css = """
        a:focus-visible { outline: 2px solid #1e4282; }
        /* 12 spacer lines so distant :focus-visible does not excuse line 18 */
        .s1 {}
        .s2 {}
        .s3 {}
        .s4 {}
        .s5 {}
        .s6 {}
        .s7 {}
        .s8 {}
        .s9 {}
        .s10 {}
        .s11 {}
        h1 { font-family: 'Inter', sans-serif; }
        body { background: black; }
        .btn { transition: all 0.3s ease; scale: 0; outline: none; }
        @keyframes pulse { from { opacity: 0; } to { opacity: 1; } }
        """
        rules = {f.rule for f in self._scan_snippet(css, "slop.css")}
        self.assertIn("slop-display-font", rules)
        self.assertIn("harsh-void-black", rules)
        self.assertIn("transition-all", rules)
        self.assertIn("scale-zero-reveal", rules)
        self.assertIn("outline-none-unsafe", rules)
        self.assertIn("missing-reduced-motion", rules)

    def test_scaleX_zero_and_local_focus_visible_are_not_false_positives(self) -> None:
        css = """
        /* Never use transition: all or scale(0) reveals */
        // Explanatory note: avoid #00F0FF neon
        .underline { transform: scaleX(0); }
        button:focus { outline: none; }
        button:focus-visible { outline: 2px solid #1e4282; outline-offset: 3px; }
        """
        self.assertEqual(self._scan_snippet(css, "safe.css"), [])

    def test_live_subagent_benchmark_regression(self) -> None:
        bench_dir = ROOT / "docs" / "benchmark"
        before_findings = audit.scan_file(bench_dir / "before.html", bench_dir, "web")
        after_findings = audit.scan_file(bench_dir / "after.html", bench_dir, "web")
        self.assertGreaterEqual(len({f.rule for f in before_findings}), 10)
        self.assertEqual(after_findings, [], f"Benchmark after.html must stay 100/100: {after_findings}")
        palettes, _, typography, navigations = brief.load_registries()
        self.assertEqual(brief.check_enamel_md(bench_dir / "ENAMEL.md", palettes, typography, navigations), 0)

    def test_tailwind_slop_and_tsx_motion_rules(self) -> None:
        tsx = """
        export function Card() {
          return (
            <motion.div
              initial={{ scale: 0 }}
              className="bg-black font-['Poppins'] outline-none flex flex-col gap-4 p-6 m-2 w-full rounded-xl shadow-md border-gray-200 text-sm items-center justify-between"
            />
          );
        }
        """
        rules = {f.rule for f in self._scan_snippet(tsx, "Card.tsx")}
        self.assertIn("scale-zero-reveal", rules)
        self.assertIn("harsh-void-black", rules)
        self.assertIn("slop-display-font", rules)
        self.assertIn("outline-none-unsafe", rules)
        self.assertIn("tailwind-utility-wall", rules)
        self.assertIn("missing-reduced-motion", rules)

    def test_tailwind_outline_none_allowed_with_focus_visible(self) -> None:
        html = '<button class="outline-none focus-visible:outline-2 focus-visible:outline-offset-2">Go</button>'
        self.assertEqual(self._scan_snippet(html, "btn.html"), [])

    def test_copy_rules_and_ignore_comments(self) -> None:
        html = """
        /* enamel-ignore: reduced-motion */
        <div class="eyebrow">// CORE CAPABILITIES</div>
        <span class="badge">AI-POWERED</span>
        <h1>Elevate Your Seamless Experience with LuminaFlow</h1>
        <p>99.9% accuracy guaranteed.</p>
        /* enamel-ignore-next-line */
        <div>Elevate Your Seamless Workflow</div>
        <div class="ignored">/* enamel-ignore */ Supercharge Next-Generation</div>
        <style>@keyframes drift { to { opacity: 1; } }</style>
        """
        findings = self._scan_snippet(html, "copy.html")
        rules = {f.rule for f in findings}
        self.assertIn("code-eyebrow", rules)
        self.assertIn("hype-pill", rules)
        self.assertIn("ai-buzzword-copy", rules)
        self.assertIn("ai-compound-name", rules)
        self.assertIn("fake-telemetry", rules)
        self.assertNotIn("missing-reduced-motion", rules)
        flagged_lines = {f.line for f in findings}
        self.assertNotIn(8, flagged_lines)
        self.assertNotIn(9, flagged_lines)

    def test_native_rules_fire_in_native_mode(self) -> None:
        kt = """
        val canvas = Color(0xFF000000)
        Scaffold(containerColor = Color.Black) {}
        """
        native_rules = {f.rule for f in self._scan_snippet(kt, "Screen.kt", mode="auto")}
        self.assertIn("native-pure-black-canvas", native_rules)

    def test_craft_score_single_file_and_multi_file_normalization(self) -> None:
        single = [
            audit.Finding("a.css", 1, "gradient-text", "error", "msg", "snip", "fix"),
            audit.Finding("a.css", 2, "transition-all", "warning", "msg", "snip", "fix"),
        ]
        s1 = audit.compute_craft_score(single, files_scanned=1)
        self.assertEqual(s1["score"], 84)
        self.assertEqual(s1["grade"], "Honest Human")

        # 50-file repo where 25 files each have 1 minor warning (0 errors) should stay ~98, NOT collapse to 0
        many = [audit.Finding(f"f{i}.css", 1, "transition-all", "warning", "m", "s") for i in range(25)]
        s50 = audit.compute_craft_score(many, files_scanned=50)
        self.assertGreaterEqual(s50["score"], 95)
        self.assertEqual(s50["clean_files"], 25)

        sarif = audit.to_sarif(single)
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertIn("Fix: fix", sarif["runs"][0]["results"][0]["message"]["text"])

    def test_cli_exit_codes_and_baseline_delta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            warn_css = tmp_dir / "warn.css"
            warn_css.write_text(".a { transition: all 0.2s; }\n", encoding="utf-8")
            clean_css = tmp_dir / "clean.css"
            clean_css.write_text(".a { transition: opacity 150ms ease; }\n", encoding="utf-8")
            md_file = tmp_dir / "notes.md"
            md_file.write_text("# Not source\n", encoding="utf-8")
            baseline = tmp_dir / "before.json"

            # Unsupported single .md exits 2 instead of silently reporting 100/100
            p_md = subprocess.run([sys.executable, str(SCRIPTS_DIR / "audit.py"), str(md_file)], capture_output=True, text=True)
            self.assertEqual(p_md.returncode, 2)

            # Warning file exits 0 non-strict, 1 under --strict
            p_warn = subprocess.run([sys.executable, str(SCRIPTS_DIR / "audit.py"), str(warn_css), "--json"], capture_output=True, text=True)
            self.assertEqual(p_warn.returncode, 0)
            baseline.write_text(p_warn.stdout, encoding="utf-8")

            p_strict = subprocess.run([sys.executable, str(SCRIPTS_DIR / "audit.py"), str(warn_css), "--strict"], capture_output=True, text=True)
            self.assertEqual(p_strict.returncode, 1)

            # Baseline delta against clean file shows positive improvement
            p_delta = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "audit.py"), str(clean_css), "--baseline", str(baseline), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_delta.returncode, 0)
            data = json.loads(p_delta.stdout)
            self.assertEqual(data["delta"]["score_diff"], 4)
            self.assertEqual(data["delta"]["warnings_diff"], -1)

    def test_before_after_example_regression(self) -> None:
        """Living regression test: .before triggers slop rules while .after produces 0 findings."""
        text = BEFORE_AFTER_PATH.read_text(encoding="utf-8")
        # Split CSS/HTML around the 'AFTER:' comment markers to test both halves independently
        before_part, after_part = text.split("/* AFTER:", maxsplit=1)
        before_findings = self._scan_snippet(before_part + "\n@media (prefers-reduced-motion: reduce) {}", "before.html")
        before_rules = {f.rule for f in before_findings}
        self.assertIn("gradient-text", before_rules)
        self.assertIn("synthetic-neon-gradient", before_rules)
        self.assertIn("chromatic-glow-shadow", before_rules)

        # Extract the clean 'After' section HTML + CSS
        after_css, html_body = after_part.split("</style>", maxsplit=1)
        _, after_html = html_body.split("After — Enamel", maxsplit=1)
        clean_after = f"<style>{after_css}\n@media (prefers-reduced-motion: reduce) {{}}</style>{after_html}"
        self.assertEqual(self._scan_snippet(clean_after, "after.html"), [])


class TestBriefAndCompiler(unittest.TestCase):
    def setUp(self) -> None:
        self.palettes, self.optics, self.typography, self.navigations = brief.load_registries()

    def test_adversarial_prompt_routing(self) -> None:
        cases = [
            ("trustworthy fintech banking platform", "coast", "quiet-workbench", "quiet-rail", "Quiet Workbench"),
            ("happy cappuccino cafe in Lisbon", "kiln", "hearth-press", "floating-pebbles", "Z-Plane Editorial Collage"),
            ("twilight flight simulator", "astrolabe", "observatory-brass", "orbital-compass", "Orbital / Constellation Field"),
            ("minimalist desert photography essay", "silt", "desert-silence", "margin-spine", "Diagonal Ribbon & Horizon Drift"),
            ("editorial podcast app for midnight jazz", "dusk", "observatory-brass", "orbital-compass", "Orbital / Constellation Field"),
            ("dark chocolate bakery and coffee roaster", "kiln", "hearth-press", "floating-pebbles", "Z-Plane Editorial Collage"),
            ("Himalayan alpine cloud tea house", "cirrus", "alpine-pennant", "catenary-pennants", "Diagonal Ribbon & Horizon Drift"),
            ("deep sea hydrothermal vent telemetry", "fathom", "bathysphere-instrument", "depth-wire", "Pinned Spatial Journey"),
            ("fintech treasury dashboard for CFOs", "coast", "quiet-workbench", "quiet-rail", "Quiet Workbench"),
        ]
        for prompt, pal, typo, nav, space in cases:
            with self.subTest(prompt=prompt):
                res = brief.recommend_brief(prompt, self.palettes, self.optics, self.typography, self.navigations)
                self.assertEqual(res["palette_key"], pal)
                self.assertEqual(res["typography_key"], typo)
                self.assertEqual(res["navigation_key"], nav)
                self.assertEqual(res["space"], space)

    def test_bespoke_fallback_and_check_errors(self) -> None:
        res = brief.recommend_brief("nordic sauna & ice bath retreat", self.palettes, self.optics, self.typography, self.navigations)
        self.assertEqual(res["confidence"], "bespoke")
        self.assertIsNotNone(res["bespoke_hint"])

        with tempfile.TemporaryDirectory() as tmp:
            bad_md = Path(tmp) / "ENAMEL.md"
            bad_md.write_text("# No meta header\n", encoding="utf-8")
            self.assertEqual(brief.check_enamel_md(bad_md, self.palettes, self.typography, self.navigations), 1)
            bad_md.write_text("enamel-meta: palette=nope typography=nope navigation=nope motion=nope\n", encoding="utf-8")
            self.assertEqual(brief.check_enamel_md(bad_md, self.palettes, self.typography, self.navigations), 1)
            self.assertEqual(brief.check_enamel_md(Path(tmp) / "missing.md", self.palettes, self.typography, self.navigations), 2)

        p_bad = subprocess.run([sys.executable, str(SCRIPTS_DIR / "brief.py"), "studio", "--palette", "nonexistent"], capture_output=True, text=True)
        self.assertEqual(p_bad.returncode, 2)

    def test_compile_tokens_light_and_dark_palettes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # Dark-native roundtrip from ENAMEL.md
            brief_path = Path(tmp) / "ENAMEL.md"
            dark_out = Path(tmp) / "dark"
            res = brief.recommend_brief("deep sea hydrothermal vent telemetry", self.palettes, self.optics, self.typography, self.navigations)
            brief_path.write_text(brief.render_enamel_md(res), encoding="utf-8")
            self.assertEqual(brief.check_enamel_md(brief_path, self.palettes, self.typography, self.navigations), 0)

            p_dark = subprocess.run(
                [sys.executable, str(ADAPTERS_DIR / "compile_tokens.py"), "--from-brief", str(brief_path), "--targets", "css", "flutter", "compose", "--out", str(dark_out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_dark.returncode, 0, p_dark.stderr)
            dark_css = (dark_out / "enamel.css").read_text(encoding="utf-8")
            self.assertIn("color-scheme: dark;", dark_css)
            self.assertNotIn("@media (prefers-color-scheme: dark)", dark_css)
            self.assertIn("brightness: Brightness.dark", (dark_out / "enamel_theme.dart").read_text(encoding="utf-8"))

            # Light adaptive palette (sunlit) emits color-scheme: light dark + dark media query
            light_out = Path(tmp) / "light"
            p_light = subprocess.run(
                [sys.executable, str(ADAPTERS_DIR / "compile_tokens.py"), "--palette", "sunlit", "--targets", "css", "design-md", "--out", str(light_out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_light.returncode, 0, p_light.stderr)
            light_css = (light_out / "enamel.css").read_text(encoding="utf-8")
            self.assertIn("color-scheme: light dark;", light_css)
            self.assertIn("@media (prefers-color-scheme: dark)", light_css)

            # Invalid palette returns non-zero
            p_err = subprocess.run(
                [sys.executable, str(ADAPTERS_DIR / "compile_tokens.py"), "--palette", "bogus", "--out", str(light_out)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p_err.returncode, 0)

    def test_multipage_routes_brief_and_html_link_integrity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site_dir = Path(tmp)
            b = brief.recommend_brief(
                "calm editorial email studio",
                self.palettes,
                self.optics,
                self.typography,
                self.navigations,
                palette_override="kiln",
            )
            routes = brief.parse_routes("Home:index.html, About:about.html")
            brief_path = site_dir / "ENAMEL.md"
            brief_path.write_text(
                brief.render_enamel_md(b, routes=routes, source_url="https://example.test"),
                encoding="utf-8",
            )

            # Missing declared route files fail brief --check
            self.assertEqual(brief.check_enamel_md(brief_path, self.palettes, self.typography, self.navigations), 1)

            # Broken relative HTML link + dead hash anchor caught by audit.py
            (site_dir / "index.html").write_text(
                '<!DOCTYPE html><html><body><a href="missing.html">Bad</a><a href="#ghost">Ghost</a></body></html>',
                encoding="utf-8",
            )
            bad_rules = {f.rule for f in audit.scan_file(site_dir / "index.html", site_dir, "web")}
            self.assertIn("broken-local-link", bad_rules)
            self.assertIn("dead-hash-anchor", bad_rules)

            # Once all declared pages & anchors exist, both brief --check and audit pass cleanly
            (site_dir / "index.html").write_text(
                '<!DOCTYPE html><html><body><main id="top"><a href="#top">Top</a><a href="about.html#story">About</a></main></body></html>',
                encoding="utf-8",
            )
            (site_dir / "about.html").write_text(
                '<!DOCTYPE html><html><body><section id="story"><a href="index.html">Home</a></section></body></html>',
                encoding="utf-8",
            )
            self.assertEqual(brief.check_enamel_md(brief_path, self.palettes, self.typography, self.navigations), 0)
            self.assertEqual(audit.scan_file(site_dir / "index.html", site_dir, "web"), [])
            self.assertEqual(audit.scan_file(site_dir / "about.html", site_dir, "web"), [])

    def test_2025_2026_slop_detectors_brief_drift_scope_and_stdin(self) -> None:
        slop_html = """<!DOCTYPE html>
<html><head><style>
  @font-face { font-family: "DisplayFallback"; size-adjust: 102%; }
  body {
    text-transform: uppercase;
    text-align: justify;
    font-family: "Geist", sans-serif;
    background-image:
      linear-gradient(to right, rgba(0,0,0,0.08) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(0,0,0,0.08) 1px, transparent 1px);
  }
  .card {
    box-shadow: 6px 6px 0 #222222;
    border-left: 4px solid #334455;
    background: repeating-linear-gradient(45deg, #eee, #eee 10px, #ddd 10px, #ddd 20px);
    transition: transform 250ms cubic-bezier(0.34, 1.56, 0.64, 1);
    letter-spacing: -0.08em;
  }
  @keyframes marquee-scroll { from { transform: translateX(0); } to { transform: translateX(-50%); } }
  @media (prefers-reduced-motion: reduce) { * { animation: none; } }
</style></head>
<body>
  <span class="hero-badge">New</span>
  <h1>Heading</h1>
  <h3>Skipped level</h3>
  <span class="w-2 h-2 rounded-full animate-pulse"></span>
  <img src="https://placehold.co/600x400" alt="stub" />
  <p>Not a tool. A platform. Craft—matters—every—single—day—for—real—humans—reading—quiet—prose—now.</p>
  <div data-enamel-ignore class="w-2 h-2 rounded-full animate-ping"></div>
</body></html>
"""
        with tempfile.TemporaryDirectory() as tmp:
            site_dir = Path(tmp)
            b = brief.recommend_brief(
                "warm kiln pottery desk",
                self.palettes,
                self.optics,
                self.typography,
                self.navigations,
                palette_override="kiln",
            )
            brief_path = site_dir / "ENAMEL.md"
            brief_path.write_text(brief.render_enamel_md(b), encoding="utf-8")
            contract = audit.load_brief_contract(brief_path)

            target = site_dir / "slop.html"
            target.write_text(slop_html, encoding="utf-8")
            findings = audit.scan_file(target, site_dir, "web", brief_contract=contract)
            rules = {f.rule for f in findings}

            for expected in (
                "decorative-grid-bg",
                "hard-offset-shadow",
                "repeating-stripes-gradient",
                "side-tab-border",
                "pulsing-dot",
                "bounce-easing",
                "marquee-no-pause",
                "extreme-negative-tracking",
                "justified-text",
                "all-caps-body",
                "hero-eyebrow-chip",
                "aphoristic-cadence",
                "em-dash-overuse",
                "skipped-heading",
                "broken-or-placeholder-image",
                "enamel-drift-color",
                "enamel-drift-font",
            ):
                self.assertIn(expected, rules, f"Expected rule '{expected}' not triggered")

            # Verify @font-face DisplayFallback did NOT trigger enamel-drift-font
            font_drifts = [f.snippet for f in findings if f.rule == "enamel-drift-font"]
            self.assertFalse(any("DisplayFallback" in s for s in font_drifts))

            # Verify data-enamel-ignore skipped animate-ping line
            self.assertEqual(sum(1 for f in findings if f.rule == "pulsing-dot"), 1)

            # Verify --scope filtering & stdin '-' CLI support
            p_stdin = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "audit.py"), "-", "--stdin-ext", ".css", "--scope", "visual", "--json"],
                input=".card { box-shadow: 6px 6px 0 #111; letter-spacing: -0.09em; }",
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_stdin.returncode, 0, p_stdin.stderr)
            payload = json.loads(p_stdin.stdout)
            self.assertEqual([f["rule"] for f in payload["findings"]], ["hard-offset-shadow"])


class TestManifestsRegistriesAndTriggerEvals(unittest.TestCase):
    def test_registries_cross_references_valid(self) -> None:
        palettes, optics, typography, navigations = brief.load_registries()
        self.assertGreaterEqual(len(palettes), 12)
        self.assertGreaterEqual(len(typography), 10)
        self.assertGreaterEqual(len(navigations), 8)
        for key, p in palettes.items():
            self.assertIn(p["recommended_typography"], typography, f"{key} invalid typography")
            self.assertIn(p["recommended_nav"], navigations, f"{key} invalid nav")
            self.assertIn(p["recommended_motion"], optics, f"{key} invalid motion")

    def test_plugin_manifest_skill_frontmatter_and_trigger_separation(self) -> None:
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        evals = json.loads(EVALS_PATH.read_text(encoding="utf-8"))

        self.assertEqual(marketplace["plugins"][0]["version"], plugin["version"], "marketplace.json version must match plugin.json")
        plugin_skills = [Path(s).name for s in plugin["skills"]]
        self.assertEqual(set(plugin_skills), set(evals["skills"]), "plugin.json and trigger-evals.json skills must match")

        # Parse every SKILL.md frontmatter description and validate full agentskills.io constraints
        skill_tokens: dict[str, set[str]] = {}
        stop = {"the", "and", "for", "with", "use", "when", "not", "into", "from", "that", "this", "our", "your", "are", "you", "can", "all", "its"}
        for s_rel in plugin["skills"]:
            skill_name = Path(s_rel).name
            self.assertRegex(skill_name, r"^[a-z0-9-]+$")
            self.assertLessEqual(len(skill_name), 64)
            skill_md = ROOT / s_rel / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            m = re.match(r"^---\n(.*?)\n---", text, re.S)
            self.assertIsNotNone(m, f"Missing YAML frontmatter in {skill_md}")
            fm = m.group(1)
            self.assertIn(f"name: {skill_name}", fm)
            self.assertIn("description:", fm)
            self.assertIn("license: MIT", fm)
            self.assertIn("compatibility:", fm)
            self.assertIn("metadata:", fm)
            self.assertIn(f'version: "{plugin["version"]}"', fm)
            desc_text = fm.split("description:", 1)[1].split("license:", 1)[0].strip()
            self.assertLessEqual(len(desc_text), 1024)
            compat_text = fm.split("compatibility:", 1)[1].split("metadata:", 1)[0].strip()
            self.assertLessEqual(len(compat_text), 500)
            # Only positive trigger portion (before "Do not use")
            pos_desc = desc_text.split("Do not use", 1)[0]
            toks = {w[:5] for w in re.findall(r"[a-z]{3,}", pos_desc.lower()) if w not in stop}
            skill_tokens[Path(s_rel).name] = toks

        # Verify unique eval IDs, positive coverage, and clear lexical separation vs negatives
        seen_ids: set[str] = set()
        covered: set[str] = set()
        pos_hits = 0
        for item in evals["should_trigger"]:
            self.assertNotIn(item["id"], seen_ids)
            seen_ids.add(item["id"])
            ptoks = {w[:5] for w in re.findall(r"[a-z]{3,}", item["prompt"].lower()) if w not in stop}
            union_desc: set[str] = set()
            for s in item["expected_skills"]:
                covered.add(s)
                union_desc |= skill_tokens[s]
            if ptoks & union_desc:
                pos_hits += 1

        self.assertEqual(covered, set(evals["skills"]))
        pos_rate = pos_hits / len(evals["should_trigger"])
        self.assertGreaterEqual(pos_rate, 0.85, f"Positive trigger description recall too low: {pos_rate:.2%}")

        self.assertGreaterEqual(len(evals["should_not_trigger"]), 20)
        for item in evals["should_not_trigger"]:
            self.assertNotIn(item["id"], seen_ids)
            seen_ids.add(item["id"])

    def test_harness_exporter_all_targets_and_claude_hook(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            # Pre-seed existing AGENTS.md, copilot-instructions.md, and .claude/settings.json
            agents_path = out_dir / "AGENTS.md"
            agents_path.write_text("# Existing Project Rules\nKeep backend strict.\n", encoding="utf-8")
            copilot_path = out_dir / ".github" / "copilot-instructions.md"
            copilot_path.parent.mkdir(parents=True, exist_ok=True)
            copilot_path.write_text("# Existing Copilot Rules\n", encoding="utf-8")
            settings_path = out_dir / ".claude" / "settings.json"
            settings_path.parent.mkdir(parents=True, exist_ok=True)
            settings_path.write_text(json.dumps({"permissions": {"allow": ["Read"]}}), encoding="utf-8")

            brief_path = out_dir / "ENAMEL.md"
            brief_path.write_text("# ENAMEL.md\nCustom bakery brief.\n", encoding="utf-8")

            written = export_harness.export_targets(out_dir, list(export_harness.ALL_TARGETS), brief_path=brief_path)
            self.assertEqual(len(written), 7)

            # Verify canonical Cursor comma-separated globs & non-destructive marker merging
            cursor_mdc = (out_dir / ".cursor" / "rules" / "enamel.mdc").read_text(encoding="utf-8")
            self.assertIn("globs: **/*.html, **/*.css", cursor_mdc)
            self.assertIn("Custom bakery brief.", cursor_mdc)

            agents_after = agents_path.read_text(encoding="utf-8")
            self.assertIn("# Existing Project Rules", agents_after)
            self.assertIn("<!-- enamel:start -->", agents_after)
            self.assertIn("# Existing Copilot Rules", copilot_path.read_text(encoding="utf-8"))

            # Idempotent re-run must not duplicate marker block or Claude hook
            export_harness.export_targets(out_dir, ["codex", "claude-hook"], brief_path=brief_path)
            self.assertEqual(agents_path.read_text(encoding="utf-8").count("<!-- enamel:start -->"), 1)
            merged = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(merged["permissions"]["allow"], ["Read"])
            self.assertEqual(len(merged["hooks"]["PostToolUse"]), 1)
            hook_entry = merged["hooks"]["PostToolUse"][0]["hooks"][0]
            self.assertIn("CLAUDE_PROJECT_DIR", hook_entry["command"])
            self.assertEqual(hook_entry["timeout"], 5)

            # Default generated hook must NEVER leak local absolute machine paths
            hook_script = out_dir / ".claude" / "hooks" / "enamel_audit_hook.py"
            hook_src = hook_script.read_text(encoding="utf-8")
            self.assertNotIn(str(ROOT), hook_src)
            self.assertIn("EXPLICIT_AUDIT = None", hook_src)

            # CLI missing --from-brief exits cleanly with code 2 (no NameError)
            p_miss = subprocess.run(
                [sys.executable, str(ADAPTERS_DIR / "export_harness.py"), "--from-brief", str(out_dir / "missing.md"), "--out", str(out_dir)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_miss.returncode, 2)

            # Execute hook with ENAMEL_AUDIT_SCRIPT env var, relative file_path, subdirectory cwd, non-dict JSON, and non-UI file
            sub = out_dir / "src"
            sub.mkdir()
            slop_css = sub / "bad.css"
            slop_css.write_text("h1 { background: linear-gradient(90deg, #a855f7, #06b6d4); -webkit-background-clip: text; }\n", encoding="utf-8")
            clean_css = sub / "good.css"
            clean_css.write_text("body { background: #fbf6ec; color: #1e1a17; }\n", encoding="utf-8")
            py_file = sub / "backend.py"
            py_file.write_text("x = 1\n", encoding="utf-8")

            env_with_audit = {"PATH": "", "ENAMEL_AUDIT_SCRIPT": str(SCRIPTS_DIR / "audit.py"), "CLAUDE_PROJECT_DIR": str(out_dir)}
            p_slop = subprocess.run(
                [sys.executable, str(hook_script)],
                input=json.dumps({"cwd": str(sub), "tool_input": {"file_path": "src/bad.css"}}),
                cwd=str(sub),
                env=env_with_audit,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_slop.returncode, 0)
            hook_out = json.loads(p_slop.stdout)
            self.assertIn("gradient-text", hook_out["hookSpecificOutput"]["additionalContext"])

            p_clean = subprocess.run(
                [sys.executable, str(hook_script)],
                input=json.dumps({"cwd": str(out_dir), "tool_input": {"file_path": str(clean_css)}}),
                env=env_with_audit,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_clean.returncode, 0)
            self.assertEqual(p_clean.stdout.strip(), "")

            for bad_payload in ("null", "[]", '"str"', "{broken"):
                p_bad = subprocess.run(
                    [sys.executable, str(hook_script)],
                    input=bad_payload,
                    env=env_with_audit,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p_bad.returncode, 0)
                self.assertEqual(p_bad.stdout.strip(), "")

            p_py = subprocess.run(
                [sys.executable, str(hook_script)],
                input=json.dumps({"cwd": str(out_dir), "tool_input": {"file_path": str(py_file)}}),
                env=env_with_audit,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_py.returncode, 0)
            self.assertEqual(p_py.stdout.strip(), "")

    def test_readme_screenshots_exist(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        imgs = re.findall(r'src="(docs/screenshots/[^"]+)"', readme)
        self.assertGreaterEqual(len(imgs), 8)
        for rel in imgs:
            self.assertTrue((ROOT / rel).is_file(), f"README image missing: {rel}")


if __name__ == "__main__":
    unittest.main()
