"""Unit tests for shared LiveStagix page discovery."""

from pathlib import Path
import tempfile
import unittest

from scripts.site_pages import (
    SiteDiscoveryError,
    analyze_page,
    discover_pages,
    discover_pages_with_errors,
    stylesheet_references,
    update_stylesheet_references,
)


class SitePagesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "_includes").mkdir()
        (self.root / "assets").mkdir()
        (self.root / "styles.css").write_text("body {}\n", encoding="utf-8")
        (self.root / "script.js").write_text("/* app */\n", encoding="utf-8")
        (self.root / "favicon.png").write_bytes(b"icon")
        (self.root / "assets/logo.svg").write_text("<svg />\n", encoding="utf-8")
        (self.root / "_includes/header.html").write_text(
            '<img src="/assets/logo.svg" alt="Logo">\n',
            encoding="utf-8",
        )
        (self.root / "_includes/footer.html").write_text(
            '<a href="/about/">About</a>\n',
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def write_page(self, path: str, front: str, body: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"---\n{front}\n---\n{body}", encoding="utf-8")

    def standard_page(self, path: str = "index.html", extra: str = "") -> None:
        self.write_page(
            path,
            f"layout: null\n{extra}".rstrip(),
            """<!doctype html>
<html lang="en">
<head>
  <title>Example page</title>
  <meta name="description" content="An example description.">
  <link rel="icon" href="/favicon.png">
  <link rel="preload" href="/styles.css?v=old" as="style">
  <link rel="stylesheet" href="/styles.css?v=old">
  <script src="/script.js"></script>
</head>
<body>
  {% include header.html %}
  <a href="/about/#top">About</a>
  {% include footer.html %}
</body>
</html>
""",
        )

    def test_discovers_front_matter_pages_and_resolves_directory_urls(self) -> None:
        self.standard_page()
        self.standard_page("guide/index.html")
        (self.root / "verification.html").write_text("<p>static</p>", encoding="utf-8")
        pages = discover_pages(self.root)
        self.assertEqual(
            [page.url for page in pages],
            [
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/guide/",
            ],
        )

    def test_page_records_assets_includes_and_explicit_dependencies(self) -> None:
        (self.root / "release.json").write_text('{"version":"1"}', encoding="utf-8")
        self.standard_page(extra="lastmod_dependencies:\n  - release.json\n")
        page = analyze_page(self.root, "index.html")
        self.assertEqual(
            set(page.dependencies),
            {
                "index.html",
                "_includes/header.html",
                "_includes/footer.html",
                "assets/logo.svg",
                "styles.css",
                "script.js",
                "favicon.png",
                "release.json",
            },
        )

    def test_stylesheet_references_include_preload_and_stylesheet(self) -> None:
        self.standard_page()
        page = analyze_page(self.root, "index.html")
        self.assertEqual(
            stylesheet_references(page),
            ("/styles.css?v=old", "/styles.css?v=old"),
        )

    def test_stylesheet_update_preserves_path_and_other_query_parameters(self) -> None:
        self.write_page(
            "guide/index.html",
            "layout: null",
            """<title>Guide</title>
<link rel="preload" href="../styles.css?v=old&amp;mode=dark" as="style">
<link rel="stylesheet" href="../styles.css?v=old&amp;mode=dark">
<link rel="icon" href="/favicon.png">
""",
        )
        page = analyze_page(self.root, "guide/index.html")
        source = (self.root / "guide/index.html").read_text(encoding="utf-8")
        updated = update_stylesheet_references(
            self.root,
            page,
            source,
            "sha256-new",
        )
        self.assertEqual(updated.count("v=sha256-new&amp;mode=dark"), 2)
        self.assertIn('href="/favicon.png"', updated)

    def test_stylesheet_update_rejects_missing_version_parameter(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            '<title>Example</title><link rel="stylesheet" href="styles.css">',
        )
        page = analyze_page(self.root, "index.html")
        source = (self.root / "index.html").read_text(encoding="utf-8")
        with self.assertRaisesRegex(SiteDiscoveryError, "exactly one v query parameter"):
            update_stylesheet_references(self.root, page, source, "sha256-new")

    def test_root_relative_and_page_relative_asset_paths_resolve(self) -> None:
        self.write_page(
            "guide/index.html",
            "layout: null",
            """<title>Guide</title>
<meta name="description" content="Guide description">
<link rel="stylesheet" href="../styles.css">
<img src="/assets/logo.svg" alt="Logo">
""",
        )
        page = analyze_page(self.root, "guide/index.html")
        self.assertIn("styles.css", page.dependencies)
        self.assertIn("assets/logo.svg", page.dependencies)

    def test_custom_permalink_is_supported_and_normalized(self) -> None:
        self.standard_page(extra='permalink: "/custom/index.html"\n')
        page = analyze_page(self.root, "index.html")
        self.assertEqual(page.url, "https://livestagix.devdas74.com/custom/")

    def test_page_renames_and_removals_update_discovered_pages(self) -> None:
        self.standard_page()
        self.standard_page("guide/index.html")

        initial = {page.source for page in discover_pages(self.root)}
        self.assertEqual(initial, {"index.html", "guide/index.html"})

        (self.root / "guide/index.html").rename(self.root / "guide.html")
        renamed = {page.source for page in discover_pages(self.root)}
        self.assertEqual(renamed, {"index.html", "guide.html"})

        (self.root / "guide.html").unlink()
        remaining = {page.source for page in discover_pages(self.root)}
        self.assertEqual(remaining, {"index.html"})

    def test_source_paths_are_percent_encoded_in_public_urls(self) -> None:
        self.standard_page("guides/space name/über.html")
        page = analyze_page(self.root, "guides/space name/über.html")
        self.assertEqual(
            page.url,
            "https://livestagix.devdas74.com/guides/space%20name/%C3%BCber.html",
        )

    def test_literal_percent_in_source_path_is_encoded(self) -> None:
        self.standard_page("guides/100%20-real.html")
        page = analyze_page(self.root, "guides/100%20-real.html")
        self.assertEqual(
            page.url,
            "https://livestagix.devdas74.com/guides/100%2520-real.html",
        )

    def test_custom_permalink_encodes_spaces_without_double_encoding_escapes(self) -> None:
        self.standard_page(extra='permalink: "/guides/a space/%E2%9C%93"\n')
        page = analyze_page(self.root, "index.html")
        self.assertEqual(
            page.url,
            "https://livestagix.devdas74.com/guides/a%20space/%E2%9C%93/",
        )

    def test_empty_first_meta_description_conflicts_with_later_value(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            """<title>Example</title>
<meta name="description" content="">
<meta name="description" content="A later description">
""",
        )
        with self.assertRaisesRegex(SiteDiscoveryError, "Conflicting meta description"):
            analyze_page(self.root, "index.html")

    def test_title_declarations_are_preserved_for_validation(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            """<title>First title</title>
<title>Second title</title>
""",
        )
        page = analyze_page(self.root, "index.html")
        self.assertEqual(page.title, "First title")
        self.assertEqual(
            page.title_declarations,
            ("First title", "Second title"),
        )

    def test_discovery_collects_independent_page_errors(self) -> None:
        (self.root / "broken-front-matter.html").write_text(
            "---\nlayout: null\n<title>Broken</title>",
            encoding="utf-8",
        )
        self.write_page(
            "missing-include.html",
            "layout: null",
            "<title>Missing include</title>{% include absent.html %}",
        )

        pages, errors = discover_pages_with_errors(self.root)

        self.assertEqual(pages, [])
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("no closing delimiter" in error for error in errors))
        self.assertTrue(any("Missing Liquid include" in error for error in errors))

    def test_strict_discovery_reports_all_independent_errors(self) -> None:
        (self.root / "broken-front-matter.html").write_text(
            "---\nlayout: null\n<title>Broken</title>",
            encoding="utf-8",
        )
        self.write_page(
            "missing-include.html",
            "layout: null",
            "<title>Missing include</title>{% include absent.html %}",
        )

        with self.assertRaisesRegex(
            SiteDiscoveryError,
            "(?s)no closing delimiter.*Missing Liquid include",
        ):
            discover_pages(self.root)

    def test_duplicate_public_urls_are_rejected(self) -> None:
        self.standard_page()
        self.standard_page("other.html", extra='permalink: "/"\n')
        with self.assertRaisesRegex(SiteDiscoveryError, "URL collision"):
            discover_pages(self.root)

    def test_invalid_permalink_is_rejected(self) -> None:
        self.standard_page(extra='permalink: "https://example.com/page"\n')
        with self.assertRaisesRegex(SiteDiscoveryError, "unsupported permalink"):
            discover_pages(self.root)

    def test_missing_local_asset_is_rejected(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            '<title>Example</title><script src="missing.js"></script>',
        )
        with self.assertRaisesRegex(SiteDiscoveryError, "does not exist"):
            analyze_page(self.root, "index.html")

    def test_missing_declared_dependency_is_rejected(self) -> None:
        self.standard_page(extra="lastmod_dependencies:\n  - absent.json\n")
        with self.assertRaisesRegex(SiteDiscoveryError, "does not exist"):
            analyze_page(self.root, "index.html")

    def test_dependency_path_traversal_is_rejected(self) -> None:
        self.standard_page(extra="lastmod_dependencies:\n  - ../outside.json\n")
        with self.assertRaisesRegex(SiteDiscoveryError, "escapes the repository"):
            analyze_page(self.root, "index.html")

    def test_nested_include_paths_are_supported(self) -> None:
        nested = self.root / "_includes/nested"
        nested.mkdir()
        (nested / "card.html").write_text(
            '<img src="/assets/logo.svg" alt="Logo">', encoding="utf-8"
        )
        self.write_page(
            "index.html",
            "layout: null",
            "<title>Example</title>{% include nested/card.html %}",
        )
        page = analyze_page(self.root, "index.html")
        self.assertIn("_includes/nested/card.html", page.dependencies)
        self.assertIn("assets/logo.svg", page.dependencies)

    def test_include_path_traversal_is_rejected(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            "<title>Example</title>{% include ../outside.html %}",
        )
        with self.assertRaisesRegex(SiteDiscoveryError, "Unsupported Liquid include path"):
            analyze_page(self.root, "index.html")

    def test_missing_include_is_rejected(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            "<title>Example</title>{% include missing.html %}",
        )
        with self.assertRaisesRegex(SiteDiscoveryError, "Missing Liquid include"):
            analyze_page(self.root, "index.html")

    def test_recursive_include_cycle_is_rejected(self) -> None:
        (self.root / "_includes/header.html").write_text(
            "{% include footer.html %}", encoding="utf-8"
        )
        (self.root / "_includes/footer.html").write_text(
            "{% include header.html %}", encoding="utf-8"
        )
        self.write_page(
            "index.html",
            "layout: null",
            "<title>Example</title>{% include header.html %}",
        )
        with self.assertRaisesRegex(SiteDiscoveryError, "include cycle"):
            analyze_page(self.root, "index.html")

    def test_liquid_and_external_links_are_not_file_dependencies(self) -> None:
        self.write_page(
            "index.html",
            "layout: null",
            """<title>Example</title>
<a href="/about/">About</a>
<a href="https://example.com/">External</a>
<img src="data:image/gif;base64,AAAA" alt="">
""",
        )
        page = analyze_page(self.root, "index.html")
        self.assertEqual(page.dependencies, ("index.html",))

    def test_excludes_hidden_underscore_and_default_excluded_directories(self) -> None:
        self.standard_page()
        self.standard_page("_draft.html")
        self.standard_page(".hidden/page.html")
        self.standard_page("vendor/page.html")
        self.standard_page("node_modules/page.html")
        self.assertEqual([page.source for page in discover_pages(self.root)], ["index.html"])


if __name__ == "__main__":
    unittest.main()
