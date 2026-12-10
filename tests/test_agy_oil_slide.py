"""Automated test suite for Oil Slide for Antigravity (agy-oil-slide)."""
from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "agy-oil-slide" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import cinema_3d_deck
import figure_restyle
import verify_deck  # noqa: E402
import dachuang_components  # noqa: E402
import deck_shell  # noqa: E402
import diy_motion_studio  # noqa: E402
import doctor  # noqa: E402
import generate_motion_bg  # noqa: E402
import html_to_pptx  # noqa: E402
import import_source  # noqa: E402
import keynote_components  # noqa: E402
import local_clean_plate  # noqa: E402
import native_chart  # noqa: E402
import pii_audit  # noqa: E402
import plate_safezone  # noqa: E402
import stage_artifact_image  # noqa: E402
import story_gate  # noqa: E402
import studio_workbench  # noqa: E402
import style_pack  # noqa: E402
import template_dna  # noqa: E402
import verify_deck  # noqa: E402
import wps_motion_scenes  # noqa: E402


ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}


class TestPluginManifestAndAssets(unittest.TestCase):
    def test_plugin_json_schema(self):
        manifest = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "agy-oil-slide")
        unknown = set(manifest.keys()) - ALLOWED_PLUGIN_KEYS
        self.assertEqual(unknown, set(), f"Unknown top-level keys in plugin.json: {unknown}")
        logo_rel = manifest["logo"]
        self.assertFalse(logo_rel.startswith(("http://", "https://", "/")))
        self.assertTrue((REPO_ROOT / logo_rel).is_file())
        self.assertEqual(len(manifest["suggestedPrompts"]), 3)

    def test_skill_and_agent_frontmatter(self):
        skill_md = (REPO_ROOT / "skills" / "agy-oil-slide" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: agy-oil-slide", skill_md)
        for agent_name in ("slide-researcher", "slide-coder"):
            raw = (REPO_ROOT / "agents" / f"{agent_name}.md").read_text(encoding="utf-8")
            self.assertIn(f"name: {agent_name}", raw)
            self.assertIn("subagent: true", raw)
            self.assertIn("mainAgent: false", raw)
            self.assertIn("tools:", raw)
        rules_md = (REPO_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertFalse(rules_md.lstrip().startswith("---"), "rules/AGENTS.md must not have frontmatter")


class TestCrossPlatformEnhancements(unittest.TestCase):
    def test_windows_cjk_font_mapping_avoids_macos_only_fonts(self):
        css_stack = '"MiSans", "Hiragino Sans GB", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif'
        latin, ea, bold = html_to_pptx.map_fonts(css_stack, 400, font_profile="windows")
        self.assertEqual(ea, "Noto Sans SC")
        self.assertFalse(bold)

        # Light weight with Microsoft YaHei stack maps to Microsoft YaHei Light on Windows
        yahei_stack = '"Hiragino Sans GB", "PingFang SC", "Microsoft YaHei", sans-serif'
        _, ea_light, _ = html_to_pptx.map_fonts(yahei_stack, 300, font_profile="windows")
        self.assertEqual(ea_light, "Microsoft YaHei Light")

        # macOS profile still preserves Hiragino Sans GB
        _, ea_mac, _ = html_to_pptx.map_fonts(css_stack, 400, font_profile="macos")
        self.assertEqual(ea_mac, "Hiragino Sans GB")

    def test_doctor_report_structure(self):
        rep = doctor.run_doctor()
        self.assertIn("core_ready", rep)
        self.assertIn("checks", rep)
        names = {c["name"] for c in rep["checks"]}
        self.assertIn("Python 3.10+", names)
        self.assertIn("PDF Rasterizer (PPTX visual diff)", names)

    def test_verify_deck_windows_soffice_helper(self):
        # Verify find_soffice returns None or an existing file path without raising
        found = verify_deck.find_soffice()
        if found is not None:
            self.assertTrue(Path(found).is_file())


class TestLocalCleanPlateAndStaging(unittest.TestCase):
    def test_local_clean_plate_region_wipe_and_uniform(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # Create synthetic 640x360 misty paper slide with dark text bar at top-left
            rng = np.random.default_rng(7)
            bg = np.clip(241 + rng.normal(0, 1.2, (360, 640, 3)), 0, 255).astype(np.uint8)
            img = bg.copy()
            img[40:90, 40:300] = [20, 30, 40]  # simulated dark headline
            img[200:340, 420:620] = [226, 83, 40]  # simulated right graphic (must remain intact!)

            src = tmp_dir / "s1.png"
            out = tmp_dir / "s1-bg.png"
            Image.fromarray(img).save(src)

            res = local_clean_plate.build_clean_plate(
                src,
                out,
                wipe_boxes=[(30, 30, 320, 100)],
                feather=4,
            )
            self.assertTrue(res["ok"])
            self.assertTrue(res["ghost_free"])
            cleaned = np.array(Image.open(out))
            # Headline region must now match light background (~241)
            self.assertGreater(float(cleaned[50:80, 60:260].mean()), 230.0)
            # Right graphic must be completely untouched
            self.assertTrue(np.array_equal(cleaned[220:320, 440:600], img[220:320, 440:600]))

            # Uniform bg mode
            out_u = tmp_dir / "uniform.png"
            res_u = local_clean_plate.build_clean_plate(src, out_u, uniform_bg=True)
            self.assertEqual(res_u["mode"], "uniform_bg")
            self.assertTrue(out_u.is_file())

    def test_stage_artifact_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "gen.jpg"
            out = tmp_dir / "assets" / "reference" / "s1.png"
            Image.new("RGB", (1344, 756), (241, 245, 248)).save(src, format="JPEG")
            res = stage_artifact_image.stage_image(src, out, ratio="16:9")
            self.assertTrue(res["ok"])
            self.assertTrue(res["ratio_ok"])
            self.assertEqual(res["size"], [1344, 756])
            self.assertTrue(out.is_file())


class TestStylePacksAndImportSource(unittest.TestCase):
    def test_style_pack_list_show_apply(self):
        packs = style_pack.list_packs()
        ids = {p["id"] for p in packs}
        self.assertTrue(
            {
                "editorial-sky-mist",
                "midnight-slate-amber",
                "prussian-cyanotype",
                "swiss-alabaster-ink",
                "apple-keynote-dark",
                "apple-ceramic-light",
                "last-boring-editorial",
            }.issubset(ids)
        )
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "deck"
            res = style_pack.apply_pack("apple-keynote-dark", deck, title="Apple Demo", ratio="16:9")
            self.assertTrue(res["ok"])
            theme = json.loads((deck / "web" / "theme.json").read_text(encoding="utf-8"))
            self.assertEqual(theme["accent"], "#2997FF")
            self.assertEqual(theme["bg_motion"], "titanium-sheen")
            self.assertEqual(theme["motion"], "cinematic")
            self.assertEqual(theme["style_pack"], "apple-keynote-dark")

    def test_import_markdown_and_docx(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            md = tmp_dir / "brief.md"
            md.write_text(
                "# Cruise Altitude Physics\n\n"
                "## Air Density\n- Drops to 34% at 10,000 m\n- Ambient temp -50 °C\n\n"
                "| Altitude | Density |\n| --- | --- |\n| 3,000 m | 74% |\n| 10,000 m | 34% |\n",
                encoding="utf-8",
            )
            res = import_source.import_document(md)
            self.assertEqual(res["title"], "Cruise Altitude Physics")
            self.assertEqual(res["table_count"], 1)
            self.assertIn("34%", res["metrics"])
            self.assertIn("10,000 m", res["metrics"])

            # Synthetic minimal .docx
            docx_path = tmp_dir / "sample.docx"
            doc_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                "<w:body>"
                '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Q4 Report</w:t></w:r></w:p>'
                "<w:p><w:r><w:t>Revenue grew 28% year over year.</w:t></w:r></w:p>"
                "</w:body></w:document>"
            )
            with zipfile.ZipFile(docx_path, "w") as zf:
                zf.writestr("word/document.xml", doc_xml)
            dres = import_source.import_document(docx_path)
            self.assertEqual(dres["title"], "Q4 Report")
            self.assertIn("28%", dres["metrics"])


class TestStudioWorkbenchAPI(unittest.TestCase):
    def test_workbench_state_and_csrf_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "deck"
            (deck / "web" / "slides").mkdir(parents=True)
            (deck / "notes").mkdir(parents=True)
            (deck / "web" / "theme.json").write_text(
                json.dumps({"title": "Test Studio", "ratio": "16:9", "motion": "none", "font_style": "sans"}),
                encoding="utf-8",
            )
            (deck / "web" / "slides" / "s01.html").write_text(
                '<!-- slide: {"slide_number": 1, "bg": "#F1F5F8"} -->\n<h1>Hello</h1>\n',
                encoding="utf-8",
            )
            (deck / "notes" / "speaker-notes.md").write_text("## Slide 1\nOpening note.\n", encoding="utf-8")

            token = "test-csrf-token"
            srv = ThreadingHTTPServer(("127.0.0.1", 0), studio_workbench.make_handler(deck, token))
            port = srv.server_address[1]
            thread = threading.Thread(target=srv.serve_forever, daemon=True)
            thread.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=5) as resp:
                    state = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(state["title"], "Test Studio")
                self.assertEqual(len(state["slides"]), 1)
                self.assertEqual(state["slides"][0]["notes"], "Opening note.")

                # POST without CSRF token must return 403
                req = urllib.request.Request(
                    f"http://127.0.0.1:{port}/api/save-theme",
                    data=json.dumps({"motion": "refined"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(req, timeout=5)
                self.assertEqual(ctx.exception.code, 403)
            finally:
                srv.shutdown()
                srv.server_close()


class TestAppleDynamicBackgrounds(unittest.TestCase):
    def test_deck_shell_emits_bg_motion_and_bg_video(self):
        html_out = deck_shell.assemble_deck_html(
            slides=[
                {"slide_number": 1, "bg": "#06080D", "bg_motion": "titanium-sheen", "html": "<h1>Pro</h1>"},
                {"slide_number": 2, "bg": "#06080D", "bg_video": "../assets/plates/loop.mp4", "html": "<h1>Air</h1>"},
            ],
            theme={"title": "Apple Stage", "motion": "cinematic", "bg_motion": "apple-aurora"},
            ratio="16:9",
        )
        self.assertIn("slide-bg-motion--titanium-sheen", html_out)
        self.assertIn('<video class="slide-bg-video" src="../assets/plates/loop.mp4"', html_out)
        self.assertIn("params.get('live')", html_out)

    def test_generate_motion_bg_and_pptx_embed(self):
        if not generate_motion_bg.find_ffmpeg():
            self.skipTest("FFmpeg not installed in CI environment")
        from pptx import Presentation

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            out_video = tmp_dir / "bg-titanium.mp4"
            res = generate_motion_bg.generate_motion_bg(
                "titanium-sheen",
                out_video,
                width=320,
                height=180,
                duration=1.0,
                fps=12,
            )
            self.assertTrue(res["ok"])
            actual_video = Path(res["video"])
            self.assertTrue(actual_video.is_file())
            self.assertGreater(res["bytes"], 1000)
            self.assertTrue(Path(res["poster"]).is_file())

            # Test PPTX bottom-layer video embedding
            pptx_path = tmp_dir / "demo.pptx"
            prs = Presentation()
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            tb = slide.shapes.add_textbox(100000, 100000, 5000000, 1000000)
            tb.text_frame.text = "Apple Keynote"
            prs.save(str(pptx_path))

            emb = generate_motion_bg.embed_video_bg_in_pptx(
                pptx_path, actual_video, Path(res["poster"]), slide_indices=[1]
            )
            self.assertEqual(emb["embedded_slides"], [1])
            prs2 = Presentation(str(pptx_path))
            # Video should be placed BEFORE the textbox in z-order (index 0)
            shapes = list(prs2.slides[0].shapes)
            self.assertEqual(len(shapes), 2)
            self.assertEqual(shapes[1].text_frame.text, "Apple Keynote")


class TestWpsUniversalMotionAndLastBoring(unittest.TestCase):
    def test_last_boring_editorial_style_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "deck"
            res = style_pack.apply_pack("last-boring-editorial", deck, title="Last Boring", ratio="16:9")
            self.assertTrue(res["ok"])
            theme = json.loads((deck / "web" / "theme.json").read_text(encoding="utf-8"))
            self.assertEqual(theme["style_pack"], "last-boring-editorial")
            self.assertEqual(theme["accent"], "#2B5CFF")

    def test_animated_gif_detection_and_wps_cursor_scene(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            gif_path = tmp_dir / "cursor.gif"
            frames = wps_motion_scenes.make_scene_07_cursor_gif(16, 64, 12)
            info = wps_motion_scenes._save_gif(frames, gif_path, fps=16, colors=16)
            self.assertGreater(info["bytes"], 50)
            self.assertTrue(html_to_pptx._is_animated_gif(gif_path))

            # Static PNG must NOT be flagged as animated GIF
            png_path = tmp_dir / "static.png"
            Image.new("RGB", (16, 16), (247, 247, 245)).save(png_path)
            self.assertFalse(html_to_pptx._is_animated_gif(png_path))

    def test_wps_universal_ooxml_transitions_and_deck_shell(self):
        from pptx import Presentation

        prs = Presentation()
        for kind, expected_tag in (
            ("fade", "fade"),
            ("push", "push"),
            ("zoom", "zoom"),
            ("zoom-out", "zoom"),
            ("split", "split"),
            ("wipe", "wipe"),
            ("uncover", "pull"),
            ("morph", "morph"),
        ):
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            applied = html_to_pptx._apply_slide_transition(slide, kind, 650)
            self.assertNotEqual(applied, "none")
            xml_str = slide._element.xml
            self.assertIn(expected_tag, xml_str)
            if kind == "morph":
                self.assertIn("<mc:Fallback>", xml_str)
                self.assertIn("<p:fade/>", xml_str)

        html_out = deck_shell.assemble_deck_html(
            slides=[
                {"slide_number": 1, "bg": "#F7F7F5", "transition": "zoom", "html": "<h1>One</h1>"},
                {"slide_number": 2, "bg": "#F7F7F5", "transition": "split", "html": "<h1>Two</h1>"},
                {"slide_number": 3, "bg": "#F7F7F5", "transition": "uncover", "html": "<h1>Three</h1>"},
            ],
            theme={"title": "WPS Motion Test", "motion": "cinematic"},
            ratio="16:9",
        )
        self.assertIn('data-transition="zoom"', html_out)
        self.assertIn('data-transition="split"', html_out)
        self.assertIn('data-transition="uncover"', html_out)


class TestDiyMotionStudio(unittest.TestCase):
    def test_diy_catalog_and_bake_and_workbench_api(self):
        cat = diy_motion_studio.get_catalog()
        engine_ids = {e["id"] for e in cat["engines"]}
        self.assertTrue({"swiss-orb", "aurora-fluid", "split-worlds", "kinetic-grid", "custom-glsl"}.issubset(engine_ids))
        self.assertEqual(len(cat["worlds"]), 6)
        self.assertIn("black-hole", cat["glsl_starters"])
        self.assertIn("ink-wash", cat["glsl_starters"])

        # Fast unit bake (pillow fallback mode verifies GIF writer + animated detection in <0.2s)
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "deck"
            (deck / "web" / "slides").mkdir(parents=True)
            (deck / "notes").mkdir(parents=True)
            (deck / "web" / "theme.json").write_text(
                json.dumps({"title": "DIY Test", "ratio": "16:9", "motion": "cinematic", "font_style": "sans"}),
                encoding="utf-8",
            )
            (deck / "web" / "slides" / "s01.html").write_text(
                '<!-- slide: {"slide_number": 1, "bg": "#06080D"} -->\n<h1>DIY</h1>\n',
                encoding="utf-8",
            )
            out_gif = deck / "assets" / "motion" / "diy_test.gif"
            res = diy_motion_studio.bake_diy_gif(
                {"engine": "aurora-fluid", "width": 160, "height": 90, "frames": 10, "fps": 16},
                out_gif,
                force_pillow=True,
            )
            self.assertTrue(res["ok"])
            self.assertTrue(html_to_pptx._is_animated_gif(out_gif))

            # Verify frontmatter patching preserves body and sets bg_image & transition
            patched = studio_workbench.patch_slide_frontmatter(
                '<!-- slide: {"slide_number": 1, "bg": "#000"} -->\n<h1>DIY</h1>\n',
                1,
                {"bg_image": "../assets/motion/diy_test.gif", "transition": "split"},
            )
            self.assertIn('"bg_image": "../assets/motion/diy_test.gif"', patched)
            self.assertIn('"transition": "split"', patched)
            self.assertIn("<h1>DIY</h1>", patched)

            # Verify GET /api/diy-catalog via workbench HTTP server
            token = "diy-csrf-token"
            srv = ThreadingHTTPServer(("127.0.0.1", 0), studio_workbench.make_handler(deck, token))
            port = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/diy-catalog", timeout=10) as resp:
                    api_cat = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(api_cat["engines"]), len(cat["engines"]))
            finally:
                srv.shutdown()
                srv.server_close()


class TestV2EcosystemUpgrades(unittest.TestCase):
    def test_template_dna_extracts_corporate_pptx_style_pack(self):
        from pptx import Presentation
        from pptx.dml.color import RGBColor

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            tpl = tmp_dir / "AcmeCorp.pptx"
            prs = Presentation()
            prs.slide_width = 12192000
            prs.slide_height = 6858000
            s = prs.slides.add_slide(prs.slide_layouts[0])
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = RGBColor(0x10, 0x18, 0x28)
            prs.save(str(tpl))

            dna = template_dna.extract_template_dna(tpl)
            self.assertTrue(dna["ok"])
            self.assertEqual(dna["canvas"]["ratio"], "16:9")
            self.assertEqual(dna["polarity"], "dark")
            self.assertEqual(dna["style_pack"]["palette"]["bg"], "#101828")
            self.assertGreater(dna["layouts_count"], 0)

    def test_story_gate_action_titles_and_ppteval_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "deck"
            (deck / "web" / "slides").mkdir(parents=True)
            (deck / "web" / "slides" / "s01.html").write_text(
                '<!-- slide: {"slide_number": 1, "polarity": "light"} -->\n<h1>每 3.6 个月能力翻倍</h1><p>2026 Q4 达到 40 小时自主任务。</p>',
                encoding="utf-8",
            )
            (deck / "web" / "slides" / "s02.html").write_text(
                '<!-- slide: {"slide_number": 2, "polarity": "dark"} -->\n<h1>背景</h1><p>这是一些泛泛的说明。</p>',
                encoding="utf-8",
            )
            rep_strict = story_gate.audit_deck_story(deck, strict=True)
            self.assertTrue(rep_strict["ok"])
            self.assertFalse(rep_strict["passed"])
            self.assertEqual(len(rep_strict["issues"]), 1)
            self.assertIn("背景", rep_strict["issues"][0])
            self.assertIn("overall", rep_strict["ppteval"])

            # Fix slide 2 into a crisp action title -> gate passes!
            (deck / "web" / "slides" / "s02.html").write_text(
                '<!-- slide: {"slide_number": 2, "polarity": "dark"} -->\n<h1>偏离一度将在 100 万公里处放大至 17,450 公里</h1><p>对齐精度决定指数级结果差异。</p>',
                encoding="utf-8",
            )
            rep_ok = story_gate.audit_deck_story(deck, strict=True)
            self.assertTrue(rep_ok["passed"])
            self.assertGreaterEqual(rep_ok["ppteval"]["overall"], 85.0)

    def test_native_chart_dual_end_svg_and_ooxml_pptx(self):
        from pptx import Presentation

        spec = {
            "type": "column",
            "title": "自主任务时长演进",
            "categories": ["2023", "2024", "2025", "2026 Q4"],
            "series": [{"name": "小时", "values": [0.1, 1.2, 8.5, 40.0], "color": "#E5231B"}],
            "unit": "h",
        }
        # 1. HTML hydration via deck_shell.py
        chart_div = f'<div class="oil-chart" style="position:absolute;left:100px;top:240px;width:900px;height:460px;" data-pptx-chart=\'{json.dumps(spec, ensure_ascii=False)}\'></div>'
        html_out = deck_shell.assemble_deck_html(
            slides=[{"slide_number": 1, "bg": "#F7F7F5", "html": f"<h1>Chart</h1>\n{chart_div}"}],
            theme={"title": "Chart Test"},
            ratio="16:9",
        )
        self.assertIn("<svg ", html_out)
        self.assertIn("自主任务时长演进", html_out)
        self.assertIn("PRESENTER HUD (P)", html_out)

        # 2. Genuine editable OOXML <c:chart> via python-pptx
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        gf = native_chart.add_native_pptx_chart(slide, 914400, 914400, 7315200, 4114800, spec)
        self.assertIsNotNone(gf)
        self.assertTrue(gf.has_chart)
        with tempfile.TemporaryDirectory() as tmp:
            out_p = Path(tmp) / "chart.pptx"
            prs.save(str(out_p))
            with zipfile.ZipFile(out_p) as zf:
                chart_xmls = [n for n in zf.namelist() if n.startswith("ppt/charts/chart")]
                self.assertEqual(len(chart_xmls), 1)
                self.assertIn("自主任务时长演进", zf.read(chart_xmls[0]).decode("utf-8"))

    def test_dachuang_style_packs_components_and_story_profile(self):
        packs = {p["id"] for p in style_pack.list_packs()}
        self.assertTrue({"dachuang-gold-editorial", "dachuang-obsidian-stage"}.issubset(packs))

        hdr = dachuang_components.render_header(
            project_code="TEST",
            section_idx=2,
            action_title="自研核心算法提效 4.6 倍",
            subtitle="副标题",
        )
        self.assertIn("is-cur", hdr)
        self.assertIn("自研核心算法提效 4.6 倍", hdr)

        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "dc"
            (deck / "web" / "slides").mkdir(parents=True)
            (deck / "notes").mkdir(parents=True)
            (deck / "web" / "slides" / "s01.html").write_text(
                '<!-- slide: {"slide_number": 1, "polarity": "dark"} -->\n'
                "<h1>痛点盲区高达 41%，自研专利算法对比竞品降本 68%</h1>"
                "<p>试点验证营收 240 万，团队一线调研 42 天助力双碳减碳。</p>"
                '<table><tr><th>维度</th><th>本团队</th></tr><tr><td>成本</td><td>3.1万</td></tr></table>'
                '<div data-pptx-chart=\'{"type":"column","categories":["A"],"series":[{"name":"S","values":[1]}]}\'></div>',
                encoding="utf-8",
            )
            (deck / "notes" / "speaker-notes.md").write_text("## Slide 1\n" + "测试演讲稿内容" * 160, encoding="utf-8")
            rep = story_gate.audit_deck_story(deck, profile="dachuang", strict=True)
            self.assertTrue(rep["passed"])
            self.assertEqual(rep["dachuang"]["pillars_covered"], 6)
            self.assertEqual(rep["dachuang"]["native_charts"], 1)
            self.assertEqual(rep["dachuang"]["comparison_tables"], 1)

    def test_v22_srtp_profile_keynote_components_preattentive_chart_and_pii_audit(self):
        from pptx import Presentation

        # 1. Style Pack #10 exists
        packs = {p["id"] for p in style_pack.list_packs()}
        self.assertIn("keynote-science-cinema", packs)

        # 2. Pre-attentive highlight_index & custom palette on native_chart (SVG + OOXML)
        spec = {
            "type": "column",
            "title": "Yield Comparison (%)",
            "categories": ["Legacy A", "Legacy B", "Breakthrough"],
            "series": [{"name": "Yield", "values": [48.0, 60.0, 85.6], "color": "#2997FF"}],
            "highlight_index": -1,
            "ink": "#F5F5F7",
            "muted": "#A1A1A6",
            "unit": "%",
        }
        svg = native_chart.render_chart_svg(spec, width=640, height=360)
        self.assertIn("#3A3F4B", svg)
        self.assertIn("#2997FF", svg)

        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        gf = native_chart.add_native_pptx_chart(slide, 914400, 914400, 7315200, 4114800, spec)
        self.assertIsNotNone(gf)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "preatt.pptx"
            prs.save(str(p))
            with zipfile.ZipFile(p) as zf:
                cxml = zf.read("ppt/charts/chart1.xml").decode("utf-8")
                self.assertIn("3A3F4B", cxml)
                self.assertIn("2997FF", cxml)

        # 3. Keynote components render cleanly (bento, roadmap, gantt, nested chart)
        bento = keynote_components.render_asymmetric_bento(
            hero={"eyebrow": "HERO", "value": "85.6%", "delta": "+6.4 pp", "bullets": ["Item A"]},
            satellites=[{"eyebrow": "S1", "value": "0.00%", "title": "Zero", "desc": "Desc"}],
        )
        self.assertIn("85.6%", bento)
        rm = keynote_components.render_process_roadmap(
            stages=[
                {"step": "STEP 01", "title": "Input", "method": "M1", "method_sub": "Sub", "items": ["A"], "output": "O1"},
                {"step": "STEP 02", "title": "Core", "method": "M2", "method_sub": "Sub", "items": ["B"], "output": "O2"},
            ]
        )
        self.assertIn("→", rm)
        gantt = keynote_components.render_gantt_timeline(
            rows=[{"phase": "P1", "title": "Init", "desc": "D", "start": 1, "end": 3, "status": "done", "deliverable": "GCI"}]
        )
        self.assertIn("M1–M3", gantt)
        ch = keynote_components.render_keynote_chart(left=84, top=240, width=720, height=500, spec=spec, dark=True)
        self.assertIn('class="oil-chart"', ch)
        self.assertIn("data-pptx-chart=", ch)

        # 4. Regression guard: extract_slide_dom.js must continue (not return) after data-pptx-chart
        dom_js = (SCRIPTS_DIR / "extract_slide_dom.js").read_text(encoding="utf-8")
        idx_chart = dom_js.find("data-pptx-chart")
        self.assertNotEqual(idx_chart, -1)
        snippet = dom_js[idx_chart : idx_chart + 480]
        self.assertIn("continue;", snippet)
        self.assertNotIn("return;", snippet)

        # 5. SRTP profile + backup slide pitch timing exclusion
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "srtp"
            (deck / "web" / "slides").mkdir(parents=True)
            (deck / "notes").mkdir(parents=True)
            (deck / "web" / "slides" / "s01.html").write_text(
                '<!-- slide: {"slide_number": 1, "polarity": "dark"} -->\n'
                "<h1>面向绿色双碳瓶颈，首次提出多物理场耦合技术路线并完成前置实测验证</h1>"
                "<p>国内外文献对比存在空白；本方案具创新性、超算平台可行性与风险预案，本科生团队明确分工与经费预算产出论文软著。</p>"
                '<table><tr><th>文献</th><th>空白</th></tr><tr><td>A</td><td>缺失耦合</td></tr></table>'
                '<div data-pptx-chart=\'{"type":"column","categories":["A"],"series":[{"name":"S","values":[1]}]}\'></div>',
                encoding="utf-8",
            )
            (deck / "web" / "slides" / "s02.html").write_text(
                '<!-- slide: {"slide_number": 2, "polarity": "light", "role": "backup"} -->\n'
                "<h1>备答一：控制方程、无量纲准则与三档 GCI 网格无关性验证</h1>"
                "<p>备答细节不计入主汇报限时。</p>",
                encoding="utf-8",
            )
            (deck / "notes" / "speaker-notes.md").write_text(
                "## Slide 1\n" + "主陈述核心讲解内容" * 110 + "\n\n## Slide 2 (Backup)\n" + "冗长备答扩展" * 400,
                encoding="utf-8",
            )
            rep = story_gate.audit_deck_story(deck, profile="srtp", strict=True)
            self.assertTrue(rep["passed"], f"SRTP gate failed: {rep['issues']} / {rep['warnings']}")
            self.assertEqual(rep["dachuang"]["pillars_covered"], 6)
            self.assertEqual(rep["dachuang"]["backup_slides"], [2])
            self.assertLess(rep["dachuang"]["est_pitch_minutes"], 6.0)

        # 6. Zero-PII scanner detects phone/home path and passes clean repo
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            (td / "clean.md").write_text("Clean documentation without secrets.\n", encoding="utf-8")
            self.assertTrue(pii_audit.scan_repo(td)["ok"])
            fake_phone = "138" + "12345678"
            (td / "leak.txt").write_text(f"Contact: {fake_phone} and SecretName\n", encoding="utf-8")
            res = pii_audit.scan_repo(td, forbidden=["SecretName"])
            self.assertFalse(res["ok"])
            self.assertEqual(res["findings_count"], 2)

    def test_v23_background_craft_and_ooxml_shadow_hygiene(self):
        from pptx import Presentation
        from pptx.dml.color import RGBColor

        # 1. DIY Motion Studio v2.3.0 ships crisp optical engines & dither-free dark baking
        cat = diy_motion_studio.get_catalog()
        engine_ids = {e["id"] for e in cat["engines"]}
        self.assertTrue({"titanium-horizon", "obsidian-bevel"}.issubset(engine_ids))
        self.assertGreaterEqual(len(engine_ids), 11)
        for eng in ("titanium-horizon", "obsidian-bevel"):
            shader = diy_motion_studio.build_fragment_shader(eng)
            self.assertIn("renderScene", shader)

        with tempfile.TemporaryDirectory() as tmp:
            gif_out = Path(tmp) / "horizon.gif"
            res = diy_motion_studio.bake_diy_gif(
                {
                    "engine": "titanium-horizon",
                    "width": 320,
                    "height": 180,
                    "frames": 8,
                    "fps": 12,
                    "dither": "none",
                },
                gif_out,
                force_pillow=True,
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["dither"], "none")
            self.assertTrue(gif_out.exists() and gif_out.stat().st_size > 200)

        # 2. OOXML shadow hygiene: add_native_shape must zero <a:effectRef idx="0">
        #    so LibreOffice / WPS never leak heavy PowerPoint theme drop shadows onto flat cards.
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        html_to_pptx.add_native_shape(
            slide,
            100,
            100,
            400,
            240,
            fill_rgba=(RGBColor(255, 255, 255), 0.92),
            border_rgba=(RGBColor(148, 163, 184), 0.28),
            border_width_px=1.0,
            radius_px=22.0,
        )
        with tempfile.TemporaryDirectory() as tmp:
            out_p = Path(tmp) / "flat_card.pptx"
            prs.save(str(out_p))
            with zipfile.ZipFile(out_p) as zf:
                sxml = zf.read("ppt/slides/slide1.xml").decode("utf-8")
                self.assertIn('effectRef idx="0"', sxml)
                self.assertNotIn('effectRef idx="2"', sxml)

    def test_v24_plate_safezone_deboxified_components_and_anti_fatigue_gate(self):
        from PIL import Image, ImageDraw

        # 1. plate_safezone.py detects left-quiet hero split, safe rect vs collision rect, and clean speckle
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "hero_split.png"
            im = Image.new("RGB", (1920, 1080), (0, 0, 0))
            draw = ImageDraw.Draw(im)
            draw.ellipse([1040, 140, 1840, 940], fill=(180, 200, 220))
            im.save(p, format="PNG")

            rep = plate_safezone.analyze_plate(
                p,
                polarity="dark",
                check_rects=[(84, 140, 880, 760), (1100, 200, 600, 600)],
            )
            self.assertTrue(rep["ok"])
            self.assertEqual(rep["recommended_layout"], "left-quiet-hero-split")
            self.assertGreaterEqual(rep["quiet_bands_px"]["left_w"], 1000)
            self.assertLess(rep["speckle_score"], 1.0)
            self.assertTrue(rep["rect_checks"][0]["safe"])
            self.assertFalse(rep["rect_checks"][1]["safe"])

        # 2. De-boxified editorial primitives render clean open HTML
        rib = keynote_components.render_editorial_kpi_ribbon(
            items=[{"label": "MAE", "value": "2.38 pp", "sub": "Verified"}],
            dark=True,
        )
        self.assertIn("2.38 pp", rib)
        stk = keynote_components.render_hairline_stack(
            items=[{"eyebrow": "A1", "value": "197 m/s", "title": "Jet", "desc": "High speed"}],
            dark=True,
        )
        self.assertIn("197 m/s", stk)
        win = keynote_components.render_macos_window_frame(
            left=84, top=220, width=800, height=500, title="GUI 01", img_src="app.png"
        )
        self.assertIn("#FF5F56", win)
        self.assertIn("app.png", win)
        orm = keynote_components.render_open_roadmap(
            stages=[
                {"step": "STEP 01", "title": "Init", "method": "M1", "method_sub": "Sub", "items": ["A"], "output": "O1"},
                {"step": "STEP 02", "title": "Opt", "method": "M2", "method_sub": "Sub", "items": ["B"], "output": "O2"},
            ]
        )
        self.assertIn("01", orm)
        self.assertIn("02", orm)
        og = keynote_components.render_open_gantt(
            rows=[{"phase": "S1", "title": "Phase", "desc": "Desc", "start": 1, "end": 4, "status": "done", "deliverable": "OK"}]
        )
        self.assertIn("M1–M4", og)

        # 3. story_gate.py v2.4.0 flags box-fatigue and consecutive identical bg_image streaks
        with tempfile.TemporaryDirectory() as tmp:
            deck = Path(tmp) / "fatigue_deck"
            (deck / "web" / "slides").mkdir(parents=True)
            for i in range(1, 7):
                cards = "".join('<div class="ak-bento-light">Card</div>' for _ in range(5))
                (deck / "web" / "slides" / f"s{i:02d}.html").write_text(
                    f'<!-- slide: {{"slide_number": {i}, "polarity": "light", "bg_image": "../assets/same.png"}} -->\n'
                    f"<h1>第 {i} 页测试数据提升 18.5% 的结论标题</h1>{cards}",
                    encoding="utf-8",
                )
            rep = story_gate.audit_deck_story(deck, strict=False)
            self.assertEqual(rep["visual_craft"]["max_same_bg_streak"], 6)
            self.assertEqual(len(rep["visual_craft"]["box_fatigue_slides"]), 6)
            joined_w = "\n".join(rep["warnings"])
            self.assertIn("背景底板连续重复", joined_w)
            self.assertIn("卡片盒审美疲劳", joined_w)

    def test_v30_cinema_3d_deck_engine_and_zero_cdn_offline_html(self):
        from PIL import Image

        # 1. Demo spec compiles cleanly into a zero-CDN self-contained 60fps 3D Cinema HTML
        demo = cinema_3d_deck.build_demo_spec()
        self.assertGreaterEqual(len(demo["scenes"]), 5)
        self.assertGreaterEqual(len(cinema_3d_deck.SCENE_TYPES), 9)
        html_out = cinema_3d_deck.compile_cinema_3d_html(demo)
        self.assertIn("<!doctype html>", html_out.lower())
        self.assertIn("flex-shrink: 0", html_out)
        self.assertIn("split-handle", html_out)
        self.assertIn("backup-modal", html_out)
        self.assertIn("triggerShatter", html_out)
        self.assertNotIn("https://cdn", html_out)
        self.assertNotIn("unpkg.com", html_out)

        # 2. Local figure & 2K hero plate paths inline cleanly as base64 data URIs
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            hero = td / "hero.png"
            Image.new("RGB", (640, 360), (10, 20, 40)).save(hero, format="PNG")
            spec = cinema_3d_deck.build_demo_spec()
            spec["scenes"][0]["beats"][1]["hero_image_path"] = "hero.png"
            compiled = cinema_3d_deck.compile_cinema_3d_html(spec, base_dir=td)
            self.assertIn("data:image/png;base64,", compiled)
            self.assertIn("hero_image_uri", compiled)

    def test_v31_rigor_gates_dark_restyle_projection_readability_and_hardening(self):
        from PIL import Image

        # 1. cinema_3d_deck v3.1.0 scene types + defense-room hardening + zero Songti fallback
        self.assertGreaterEqual(len(cinema_3d_deck.SCENE_TYPES), 14)
        for st in ("literature-matrix", "geometry-wireframe", "roadmap-flow", "dark-figure-stage", "team-gantt"):
            self.assertIn(st, cinema_3d_deck.SCENE_TYPES)
        demo = cinema_3d_deck.build_demo_spec()
        html_out = cinema_3d_deck.compile_cinema_3d_html(demo)
        self.assertIn("fmtVal(", html_out)
        self.assertIn("drawCanvas2DBackdrop", html_out)
        self.assertIn("LITE_MODE", html_out)
        self.assertIn("blackout-curtain", html_out)
        self.assertIn("Q 专家备答", html_out)
        self.assertIn("hotspot_bias", html_out)
        # v3.2.0 art-director polish tokens (light/dark ceramic polarity, borderless transparent figures, depth-fog wireframe)
        self.assertIn("renderCeramicLight", html_out)
        self.assertIn("light-slide", html_out)
        self.assertIn("floating-fig", html_out)
        self.assertIn("eng-frame", html_out)

        # 2. E1 / E2 / E3 / E5 story_gate.audit_cinema_spec catches hype, timeline contradiction, & red misuse
        bad_spec = {
            "scenes": [
                {
                    "id": "s1",
                    "scene_type": "optical-tower",
                    "bars": [{"label": "Opt", "value": 85.6, "highlight": True}],
                    "beats": [
                        {
                            "headline": "首次全闭环一举拉升至 0.00% 返熔",
                            "kpis": [
                                {"label": "M1–M6（已完成）", "value": "81.7%", "sub": "误差降幅", "color": "#E8453C"},
                            ],
                        }
                    ],
                }
            ]
        }
        rep_bad = story_gate.audit_cinema_spec(bad_spec, profile="srtp")
        self.assertFalse(rep_bad["passed"])
        self.assertGreaterEqual(len(rep_bad["absolute_claims"]), 2)
        self.assertGreaterEqual(len(rep_bad["color_conflicts"]), 1)
        self.assertEqual(rep_bad["untagged_sim_bars"], 1)

        # 3. E8 figure_restyle crop & dark-adapt work cleanly on raster figures
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            src = td / "white_plot.png"
            im = Image.new("RGB", (400, 200), (255, 255, 255))
            im.save(src, format="PNG")
            cropped = td / "crop.png"
            dark = td / "dark.png"
            r_crop = figure_restyle.crop_panel(src, cropped, (0.25, 0.0, 0.75, 1.0))
            self.assertTrue(r_crop["ok"])
            self.assertEqual(r_crop["crop_size"], [200, 200])
            r_dark = figure_restyle.restyle_white_figure_dark(src, dark)
            self.assertTrue(r_dark["ok"])
            with Image.open(dark) as dm:
                px = dm.getpixel((10, 10))
                self.assertLess(max(px), 40)

            # 4. E10 verify_deck.audit_projection_readability catches sub-12px fonts and passes >=12px HTML
            ok_html = td / "ok.html"
            ok_html.write_text(html_out, encoding="utf-8")
            rd_ok = verify_deck.audit_projection_readability(ok_html, min_font_px=12.0)
            self.assertTrue(rd_ok["ok"], f"Unexpected sub-12px hits: {rd_ok['samples']}")

            bad_html = td / "tiny.html"
            bad_html.write_text("<div style='font-size:8px'>tiny</div>", encoding="utf-8")
            rd_bad = verify_deck.audit_projection_readability(bad_html, min_font_px=12.0)
            self.assertFalse(rd_bad["ok"])
            self.assertEqual(rd_bad["violations"], 1)


if __name__ == "__main__":
    unittest.main()
