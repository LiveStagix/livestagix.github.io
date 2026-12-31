"""Unit tests for IndexNow changed-file URL selection."""

from pathlib import Path
import tempfile
import unittest

from scripts.site_indexnow import affected_page_urls
from scripts.site_pages import SiteDiscoveryError


class SiteIndexNowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "_includes").mkdir()
        (self.root / "styles.css").write_text("body {}\n", encoding="utf-8")
        (self.root / "script.js").write_text("/* shared */\n", encoding="utf-8")
        (self.root / "release.json").write_text('{"version":"1"}\n', encoding="utf-8")
        (self.root / "_includes/header.html").write_text(
            '<header>Shared</header>\n', encoding="utf-8"
        )
        self.write_page(
            "index.html",
            "lastmod_dependencies:\n  - release.json\n",
            '<title>Home</title>\n'
            '<link rel="stylesheet" href="/styles.css?v=1">\n'
            '<script src="/script.js"></script>\n'
            '{% include header.html %}\n',
        )
        self.write_page(
            "guide/index.html",
            "",
            '<title>Guide</title>\n'
            '<link rel="stylesheet" href="/styles.css?v=1">\n'
            '<script src="/script.js"></script>\n',
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def write_page(self, path: str, extra_front_matter: str, body: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            f"---\nlayout: null\n{extra_front_matter}---\n{body}",
            encoding="utf-8",
        )

    def test_page_source_change_selects_only_that_page(self) -> None:
        self.assertEqual(
            affected_page_urls(self.root, {"guide/index.html"}),
            ["https://livestagix.devdas74.com/guide/"],
        )

    def test_shared_stylesheet_selects_all_pages_that_reference_it(self) -> None:
        self.assertEqual(
            affected_page_urls(self.root, {"styles.css"}),
            [
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/guide/",
            ],
        )

    def test_shared_include_selects_only_pages_that_include_it(self) -> None:
        self.assertEqual(
            affected_page_urls(self.root, {"_includes/header.html"}),
            ["https://livestagix.devdas74.com/"],
        )

    def test_explicit_runtime_dependency_selects_its_page(self) -> None:
        self.assertEqual(
            affected_page_urls(self.root, {"release.json"}),
            ["https://livestagix.devdas74.com/"],
        )

    def test_unrelated_and_deleted_page_paths_select_no_current_url(self) -> None:
        self.assertEqual(
            affected_page_urls(self.root, {"README.md", "old-page/index.html"}),
            [],
        )

    def test_all_pages_mode_returns_discovered_pages(self) -> None:
        self.assertEqual(
            affected_page_urls(self.root, set(), all_pages=True),
            [
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/guide/",
            ],
        )

    def test_rejects_paths_that_escape_repository(self) -> None:
        with self.assertRaisesRegex(SiteDiscoveryError, "escapes the repository"):
            affected_page_urls(self.root, {"../outside.txt"})

    def test_discovery_errors_fail_selection_instead_of_partial_submission(self) -> None:
        self.write_page("broken.html", "", '{% include missing.html %}')
        with self.assertRaisesRegex(SiteDiscoveryError, "Missing Liquid include"):
            affected_page_urls(self.root, {"index.html"})


if __name__ == "__main__":
    unittest.main()
