"""Standalone link, manifest, web-render and Compose checks for template_pitch_deck."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]


def text(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


class StandaloneChecks(unittest.TestCase):
    def test_export_and_publication_manifests_match_tracked_tree(self) -> None:
        script = ROOT / ".github" / "checks" / "check_manifest_inventory.py"
        result = subprocess.run(
            [sys.executable, "-I", str(script), "--root", str(ROOT)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("match the tracked tree", result.stdout)

    def test_markdown_links_resolve_inside_the_repository(self) -> None:
        pages = (
            "TODO.md",
            ".agents/skills/template-pitch-deck/SKILL.md",
            "docs/manuscript/README.md",
            "output/web/_combined_manuscript.md",
        )
        for name in pages:
            page = ROOT / name
            for href in re.findall(r"\]\(([^)\s]+)\)", text(name)):
                url = urlsplit(href)
                if url.scheme or url.netloc or not url.path or url.path.startswith("#"):
                    continue
                with self.subTest(page=name, href=href):
                    target = (page.parent / unquote(url.path)).resolve()
                    self.assertTrue(target.is_relative_to(ROOT), target)
                    self.assertTrue(target.exists(), target)

    def test_web_render_local_links_resolve(self) -> None:
        for page in sorted((ROOT / "output" / "web").glob("*.html")):
            for href in re.findall(r'(?:href|src)="([^"]+)"', page.read_text(encoding="utf-8")):
                url = urlsplit(href)
                if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
                    continue
                with self.subTest(page=page.name, href=href):
                    target = (page.parent / unquote(url.path)).resolve()
                    self.assertTrue(target.is_relative_to(ROOT), target)
                    self.assertTrue(target.exists(), target)

    def test_composition_receipt_matches_combined_markdown(self) -> None:
        receipt = json.loads(text("output/reports/manuscript_composition.json"))
        combined = ROOT / receipt["combined_path"]
        self.assertEqual(
            hashlib.sha256(combined.read_bytes()).hexdigest(), receipt["combined_sha256"]
        )
        self.assertEqual(combined.stat().st_size, receipt["combined_size_bytes"])
        for row in receipt["ordered_inputs"]:
            source = ROOT / row["path"]
            self.assertTrue(source.is_file(), source)
            self.assertEqual(
                hashlib.sha256(source.read_bytes()).hexdigest(), row["sha256"], row["path"]
            )
            self.assertEqual(source.stat().st_size, row["size_bytes"], row["path"])

    def test_artifact_manifest_matches_output_tree(self) -> None:
        manifest = json.loads(text("output/reports/artifact_manifest.json"))
        self.assertEqual(manifest.get("issues"), [])
        self.assertEqual(manifest.get("inventory_mode"), "stable-shippable-output-v1")
        paths = {entry["path"] for entry in manifest["entries"]}
        for entry in manifest["entries"]:
            path = ROOT / entry["path"]
            with self.subTest(path=entry["path"]):
                self.assertTrue(path.is_file(), path)
                content = path.read_bytes()
                self.assertEqual(hashlib.sha256(content).hexdigest(), entry["sha256"])
                self.assertEqual(len(content), entry["size_bytes"])
                self.assertTrue(entry["contract_match"])
        for required in (
            "output/pdf/template_template_pitch_short.pdf",
            "output/pptx/template_template_pitch_short.pptx",
            "output/slides_standalone/template_template_long/slide_57.md",
            "output/slides_standalone/template_template_medium/slide_38.md",
            "output/reports/manuscript_composition.json",
            "output/web/manuscript__05_methodology.html",
            "output/web/assets/source-web-fonts.js",
        ):
            self.assertIn(required, paths)

    def test_compose_context_supplies_dockerfile_copy_inputs(self) -> None:
        docker_dir = ROOT / "_template_resources" / "infrastructure" / "docker"
        compose = (docker_dir / "docker-compose.yml").read_text(encoding="utf-8")
        context_match = re.search(r"(?m)^\s*context:\s*(\S+)\s*$", compose)
        dockerfile_match = re.search(r"(?m)^\s*dockerfile:\s*(\S+)\s*$", compose)
        self.assertIsNotNone(context_match)
        self.assertIsNotNone(dockerfile_match)
        context = (docker_dir / context_match.group(1)).resolve()
        dockerfile = context / dockerfile_match.group(1)
        self.assertEqual(context, ROOT)
        self.assertTrue(dockerfile.is_file(), dockerfile)
        docker_text = dockerfile.read_text(encoding="utf-8")
        for name in ("pyproject.toml", "uv.lock", ".python-version"):
            self.assertTrue((context / name).is_file(), context / name)
        copy_line = next(
            line for line in docker_text.splitlines() if line.startswith("COPY ") and "pyproject.toml" in line
        )
        for name in ("pyproject.toml", "uv.lock", ".python-version"):
            self.assertIn(name, copy_line)
        python_pin = (context / ".python-version").read_text(encoding="utf-8").strip()
        self.assertIn(f"FROM python:{python_pin}-slim", docker_text)
        volume_match = re.search(r"(?m)^\s*-\s*(\S+):/home/research/template\s*$", compose)
        self.assertIsNotNone(volume_match)
        self.assertEqual((docker_dir / volume_match.group(1)).resolve(), ROOT)


if __name__ == "__main__":
    unittest.main()
