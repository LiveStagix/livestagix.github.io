"""Unit tests for the read-only technical SEO validator."""

from pathlib import Path
import tempfile
import unittest

from scripts.seo_validator import validate_site


class SEOValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.page_source = """---
layout: null
---
<!doctype html>
<html lang="en">
<head>
  <title>Example page</title>
  <meta name="description" content="A sufficiently descriptive example page for testing.">
  <link rel="canonical" href="https://livestagix.devdas74.com/">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Example page">
  <meta property="og:description" content="A sufficiently descriptive example page for testing.">
  <meta property="og:image" content="https://livestagix.devdas74.com/social-preview.png">
  <meta property="og:url" content="https://livestagix.devdas74.com/">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Example page">
  <meta name="twitter:description" content="A sufficiently descriptive example page for testing.">
  <meta name="twitter:image" content="https://livestagix.devdas74.com/social-preview.png">
  <script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage"}</script>
</head>
<body>
  <h1>Example</h1>
  <img src="/image.png" alt="">
</body>
</html>
"""
        self.write_page("index.html", self.page_source)
        (self.root / "image.png").write_bytes(b"fixture image")
        self.write_sitemap(["https://livestagix.devdas74.com/"])
        (self.root / "robots.txt").write_text(
            "User-agent: *\nAllow: /\n\nSitemap: https://livestagix.devdas74.com/sitemap.xml\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def write_page(self, path: str, source: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")

    def write_sitemap(self, locations: list[str]) -> None:
        entries = "".join(
            f"<url><loc>{location}</loc><lastmod>2026-12-12</lastmod></url>"
            for location in locations
        )
        (self.root / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + entries
            + "</urlset>",
            encoding="utf-8",
        )

    def codes(self, findings: list) -> set[str]:
        return {finding.code for finding in findings}

    def test_clean_site_has_no_findings_and_is_read_only(self) -> None:
        before = {
            path.relative_to(self.root): path.read_bytes()
            for path in self.root.rglob("*")
            if path.is_file()
        }

        findings = validate_site(self.root)

        after = {
            path.relative_to(self.root): path.read_bytes()
            for path in self.root.rglob("*")
            if path.is_file()
        }
        self.assertEqual(findings, [])
        self.assertEqual(before, after)

    def test_missing_title_is_blocking(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace("<title>Example page</title>", ""),
        )
        self.assertIn("E01", self.codes(validate_site(self.root)))

    def test_conflicting_title_declarations_are_blocking(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace(
                "<title>Example page</title>",
                "<title>First title</title><title>Different title</title>",
            ),
        )
        self.assertIn("E02", self.codes(validate_site(self.root)))

    def test_identical_repeated_title_declarations_are_not_conflicting(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace(
                "<title>Example page</title>",
                "<title>Example page</title><title>Example page</title>",
            ),
        )
        self.assertNotIn("E02", self.codes(validate_site(self.root)))

    def test_malformed_and_duplicate_canonical_declarations_are_blocking(self) -> None:
        malformed = self.page_source.replace(
            'href="https://livestagix.devdas74.com/"',
            'href="/relative/"',
            1,
        )
        self.write_page("index.html", malformed)
        self.assertIn("E03", self.codes(validate_site(self.root)))

        duplicated = self.page_source.replace(
            "</head>",
            '<link rel="canonical" href="https://livestagix.devdas74.com/">\n</head>',
        )
        self.write_page("index.html", duplicated)
        self.assertIn("E03", self.codes(validate_site(self.root)))

    def test_unexpected_absolute_canonical_url_is_blocking(self) -> None:
        source = self.page_source.replace(
            'href="https://livestagix.devdas74.com/"',
            'href="https://example.com/"',
            1,
        )
        self.write_page("index.html", source)
        self.assertIn("E03", self.codes(validate_site(self.root)))

    def test_empty_and_nonempty_title_declarations_conflict(self) -> None:
        source = self.page_source.replace(
            "<title>Example page</title>",
            "<title></title><title>Example page</title>",
        )
        self.write_page("index.html", source)
        self.assertIn("E02", self.codes(validate_site(self.root)))

    def test_missing_canonical_is_a_warning(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace(
                '<link rel="canonical" href="https://livestagix.devdas74.com/">',
                "",
            ),
        )
        findings = validate_site(self.root)
        self.assertIn("W08", self.codes(findings))
        self.assertFalse(any(item.severity == "ERROR" for item in findings))

    def test_noindex_is_blocking(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace(
                "</head>",
                '<meta name="robots" content="noindex, nofollow">\n</head>',
            ),
        )
        self.assertIn("E04", self.codes(validate_site(self.root)))

    def test_sitemap_outside_site_origin_is_blocking(self) -> None:
        self.write_sitemap(["https://example.com/"])
        self.assertIn("E07", self.codes(validate_site(self.root)))

    def test_invalid_sitemap_lastmod_is_blocking(self) -> None:
        (self.root / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            '<url><loc>https://livestagix.devdas74.com/</loc>'
            '<lastmod>not-a-date</lastmod></url></urlset>',
            encoding="utf-8",
        )
        self.assertIn("E05", self.codes(validate_site(self.root)))

    def test_sitemap_invalid_xml_is_blocking(self) -> None:
        (self.root / "sitemap.xml").write_text("<urlset>", encoding="utf-8")
        self.assertIn("E05", self.codes(validate_site(self.root)))

    def test_sitemap_missing_duplicate_and_unexpected_urls_are_reported(self) -> None:
        self.write_page(
            "other.html",
            "---\nlayout: null\n---\n<title>Other page</title>",
        )
        self.write_sitemap(
            [
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/unexpected/",
            ]
        )
        findings = validate_site(self.root)
        self.assertIn("E06", self.codes(findings))

    def test_missing_sitemap_declaration_is_warning_only(self) -> None:
        (self.root / "robots.txt").write_text(
            "User-agent: *\nAllow: /\n",
            encoding="utf-8",
        )
        findings = validate_site(self.root)
        self.assertIn("W13", self.codes(findings))
        self.assertFalse(any(item.severity == "ERROR" for item in findings))

    def test_robots_disallow_is_blocking(self) -> None:
        (self.root / "robots.txt").write_text(
            "User-agent: *\nDisallow: /\nSitemap: https://livestagix.devdas74.com/sitemap.xml\n",
            encoding="utf-8",
        )
        self.assertIn("E08", self.codes(validate_site(self.root)))

    def test_more_specific_allow_overrides_robots_disallow(self) -> None:
        (self.root / "robots.txt").write_text(
            (
                "User-agent: *\nDisallow: /\nAllow: /$\n"
                "Sitemap: https://livestagix.devdas74.com/sitemap.xml\n"
            ),
            encoding="utf-8",
        )
        self.assertNotIn("E08", self.codes(validate_site(self.root)))

    def test_specific_search_bot_disallow_is_blocking(self) -> None:
        (self.root / "robots.txt").write_text(
            "User-agent: *\nAllow: /\n\n"
            "User-agent: Googlebot\nDisallow: /\n"
            "Sitemap: https://livestagix.devdas74.com/sitemap.xml\n",
            encoding="utf-8",
        )
        self.assertIn("E08", self.codes(validate_site(self.root)))

    def test_validator_reports_multiple_discovery_errors(self) -> None:
        (self.root / "broken-front-matter.html").write_text(
            "---\nlayout: null\n<title>Broken</title>",
            encoding="utf-8",
        )
        self.write_page(
            "missing-asset.html",
            self.page_source.replace(
                '<img src="/image.png" alt="">',
                '<img src="/missing.png" alt="">',
            ).replace(
                'href="https://livestagix.devdas74.com/"',
                'href="https://livestagix.devdas74.com/missing-asset.html"',
            ),
        )
        findings = validate_site(self.root)
        discovery_errors = [
            item for item in findings
            if item.code == "E00" and item.source == "page discovery"
        ]
        self.assertEqual(len(discovery_errors), 2)

    def test_description_and_title_length_heuristics_are_warnings(self) -> None:
        source = self.page_source.replace(
            "<title>Example page</title>",
            "<title>" + ("Long title " * 7) + "</title>",
        ).replace(
            'content="A sufficiently descriptive example page for testing."',
            'content="Short description."',
            1,
        )
        self.write_page("index.html", source)
        codes = self.codes(validate_site(self.root))
        self.assertTrue({"W04", "W05"}.issubset(codes))

    def test_missing_sharing_metadata_is_warning_only(self) -> None:
        source = self.page_source
        for line in (
            '  <meta property="og:type" content="website">\n',
            '  <meta property="og:title" content="Example page">\n',
            (
                '  <meta property="og:description" '
                'content="A sufficiently descriptive example page for testing.">\n'
            ),
            (
                '  <meta property="og:image" '
                'content="https://livestagix.devdas74.com/social-preview.png">\n'
            ),
            '  <meta property="og:url" content="https://livestagix.devdas74.com/">\n',
            '  <meta name="twitter:card" content="summary_large_image">\n',
            '  <meta name="twitter:title" content="Example page">\n',
            (
                '  <meta name="twitter:description" '
                'content="A sufficiently descriptive example page for testing.">\n'
            ),
            (
                '  <meta name="twitter:image" '
                'content="https://livestagix.devdas74.com/social-preview.png">\n'
            ),
        ):
            source = source.replace(line, "")
        self.write_page("index.html", source)
        findings = validate_site(self.root)
        self.assertIn("W06", self.codes(findings))
        self.assertIn("W07", self.codes(findings))
        self.assertFalse(any(item.severity == "ERROR" for item in findings))

    def test_invalid_json_ld_is_a_warning(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace(
                '{"@context":"https://schema.org","@type":"WebPage"}',
                "{not-json}",
            ),
        )
        self.assertIn("W09", self.codes(validate_site(self.root)))

    def test_missing_h1_alt_and_language_are_warnings(self) -> None:
        source = self.page_source.replace('<html lang="en">', "<html>")
        source = source.replace("<h1>Example</h1>", "")
        source = source.replace('<img src="/image.png" alt="">', '<img src="/image.png">')
        self.write_page("index.html", source)
        codes = self.codes(validate_site(self.root))
        self.assertTrue({"W10", "W11", "W12"}.issubset(codes))

    def test_duplicate_titles_and_descriptions_across_pages_are_warnings(self) -> None:
        second = self.page_source.replace(
            "https://livestagix.devdas74.com/",
            "https://livestagix.devdas74.com/other.html",
        )
        self.write_page("other.html", second)
        self.write_sitemap(
            [
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/other.html",
            ]
        )
        codes = self.codes(validate_site(self.root))
        self.assertTrue({"W02", "W03"}.issubset(codes))

    def test_warning_only_findings_do_not_change_error_severity(self) -> None:
        self.write_page(
            "index.html",
            self.page_source.replace(
                (
                    '<meta name="description" '
                    'content="A sufficiently descriptive example page for testing.">'
                ),
                "",
            ),
        )
        findings = validate_site(self.root)
        self.assertIn("W01", self.codes(findings))
        self.assertFalse(any(item.severity == "ERROR" for item in findings))


if __name__ == "__main__":
    unittest.main()
