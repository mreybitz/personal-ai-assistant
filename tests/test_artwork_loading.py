"""Artwork added during a running deployment must load without a module reload."""

from base64 import b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import grinch_ui


class ArtworkLoadingTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.assets = root / "static"
        self.assets.mkdir()
        source = patch.object(grinch_ui, "__file__", str(root / "grinch_ui.py"))
        source.start()
        self.addCleanup(source.stop)
        grinch_ui._stylesheet.clear()
        self.addCleanup(grinch_ui._stylesheet.clear)

    def render(self, css):
        return grinch_ui._stylesheet(css, grinch_ui._artwork_versions(css))

    def test_new_background_is_discovered_in_the_same_running_process(self):
        (self.assets / "original.webp").write_bytes(b"original artwork")
        self.render('.scene {background:url("app/static/original.webp")}')
        # This models a git deployment adding artwork after Python imported the UI.
        pixels = b"newly deployed background"
        (self.assets / "new-scene.png").write_bytes(pixels)
        result = self.render('.scene {background:url("app/static/new-scene.png")}')
        self.assertNotIn("app/static/", result)
        self.assertIn("data:image/png;base64," + b64encode(pixels).decode(), result)

    def test_replacing_an_asset_invalidates_its_cached_stylesheet(self):
        asset = self.assets / "scene.png"
        css = '.scene {background:url("app/static/scene.png")}'
        asset.write_bytes(b"old")
        before = self.render(css)
        asset.write_bytes(b"updated background")
        after = self.render(css)
        self.assertNotEqual(before, after)
        self.assertIn(b64encode(b"updated background").decode(), after)

    def test_background_and_svg_mask_are_both_embedded_with_their_mime_types(self):
        (self.assets / "reference.webp").write_bytes(b"source artwork")
        (self.assets / "outline.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        css = '.figure {background:url("app/static/reference.webp");mask:url("app/static/outline.svg")}'
        result = self.render(css)
        self.assertNotIn("app/static/", result)
        self.assertIn("data:image/webp;base64,", result)
        self.assertIn("data:image/svg+xml;base64,", result)


if __name__ == "__main__":
    unittest.main()
