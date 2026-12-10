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

import deck_shell  # noqa: E402
import diy_motion_studio  # noqa: E402
import doctor  # noqa: E402
import generate_motion_bg  # noqa: E402
import html_to_pptx  # noqa: E402
import import_source  # noqa: E402
import local_clean_plate  # noqa: E402
import stage_artifact_image  # noqa: E402
import studio_workbench  # noqa: E402
import style_pack  # noqa: E402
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


if __name__ == "__main__":
    unittest.main()
