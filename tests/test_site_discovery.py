"""Unit tests for generated sitemap and feed resources."""

from datetime import datetime, timezone
from pathlib import Path
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from scripts.site_pages import Page
from scripts.update_site_discovery import (
    ATOM_NAMESPACE,
    SITEMAP_NAMESPACE,
    build_outputs,
    check_outputs,
    latest_dependency_update,
    write_outputs,
)


class SiteDiscoveryGeneratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def sample_pages(self) -> list[Page]:
        return [
            Page(
                source="index.html",
                url="https://livestagix.devdas74.com/",
                title="Home & Motion",
                description="Homepage description.",
                stylesheets=("styles.css?v=1",),
                dependencies=("index.html", "release.json"),
            ),
            Page(
                source="guide/index.html",
                url="https://livestagix.devdas74.com/guide/",
                title="User Guide",
                description="Guide description.",
                stylesheets=("styles.css?v=1",),
                dependencies=("guide/index.html",),
            ),
        ]

    def test_builds_all_four_outputs_from_page_metadata(self) -> None:
        pages = self.sample_pages()
        updates = {
            "index.html": datetime(2026, 12, 1, 12, 30, tzinfo=timezone.utc),
            "guide/index.html": datetime(2026, 12, 2, 8, 15, tzinfo=timezone.utc),
        }
        outputs = build_outputs(pages, updates)
        self.assertEqual(
            set(outputs),
            {"sitemap.xml", "feed.xml", "rss.xml", "sitemap.txt"},
        )

        sitemap = ET.fromstring(outputs["sitemap.xml"])
        sitemap_urls = [
            node.text
            for node in sitemap.findall(f"{{{SITEMAP_NAMESPACE}}}url/{{{SITEMAP_NAMESPACE}}}loc")
        ]
        self.assertEqual(
            sitemap_urls,
            [
                "https://livestagix.devdas74.com/",
                "https://livestagix.devdas74.com/guide/",
            ],
        )

        atom = ET.fromstring(outputs["feed.xml"])
        atom_entries = atom.findall(f"{{{ATOM_NAMESPACE}}}entry")
        self.assertEqual(len(atom_entries), 2)
        self.assertEqual(
            atom_entries[0].findtext(f"{{{ATOM_NAMESPACE}}}title"),
            "Home & Motion",
        )
        self.assertEqual(
            atom_entries[0].findtext(f"{{{ATOM_NAMESPACE}}}summary"),
            "Homepage description.",
        )

        rss = ET.fromstring(outputs["rss.xml"])
        items = rss.findall("./channel/item")
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0].findtext("title"), "Home & Motion")
        self.assertEqual(items[0].findtext("description"), "Homepage description.")
        self.assertEqual(
            outputs["sitemap.txt"],
            "https://livestagix.devdas74.com/\nhttps://livestagix.devdas74.com/guide/\n",
        )

    def test_missing_page_title_blocks_feed_generation(self) -> None:
        page = Page(
            source="index.html",
            url="https://livestagix.devdas74.com/",
            title="",
            description="",
            stylesheets=(),
            dependencies=("index.html",),
        )
        with self.assertRaisesRegex(ValueError, "missing HTML title"):
            build_outputs(
                [page],
                {"index.html": datetime(2026, 12, 1, tzinfo=timezone.utc)},
            )

    def test_conflicting_page_titles_block_feed_generation(self) -> None:
        page = Page(
            source="index.html",
            url="https://livestagix.devdas74.com/",
            title="First title",
            description="Description",
            stylesheets=(),
            dependencies=("index.html",),
            title_declarations=("First title", "Second title"),
        )
        with self.assertRaisesRegex(ValueError, "conflicting HTML title"):
            build_outputs(
                [page],
                {"index.html": datetime(2026, 12, 1, tzinfo=timezone.utc)},
            )

    def test_missing_descriptions_do_not_get_invented_fallback_copy(self) -> None:
        page = Page(
            source="index.html",
            url="https://livestagix.devdas74.com/",
            title="Home",
            description="",
            stylesheets=(),
            dependencies=("index.html",),
        )
        outputs = build_outputs(
            [page],
            {"index.html": datetime(2026, 12, 1, tzinfo=timezone.utc)},
        )
        atom = ET.fromstring(outputs["feed.xml"])
        summary = atom.find(f".//{{{ATOM_NAMESPACE}}}summary")
        self.assertIsNotNone(summary)
        self.assertEqual(summary.text, None)

    def test_requires_exact_timestamp_coverage_and_timezone(self) -> None:
        pages = self.sample_pages()
        with self.assertRaisesRegex(ValueError, "exactly one"):
            build_outputs(pages, {"index.html": datetime.now(timezone.utc)})
        with self.assertRaisesRegex(ValueError, "no timezone"):
            build_outputs(
                pages,
                {
                    "index.html": datetime(2026, 12, 1),
                    "guide/index.html": datetime(2026, 12, 2, tzinfo=timezone.utc),
                },
            )

    def test_write_outputs_only_changes_different_files(self) -> None:
        outputs = {"sitemap.txt": "https://livestagix.devdas74.com/\n"}
        self.assertEqual(write_outputs(self.root, outputs), ["sitemap.txt"])
        self.assertEqual(write_outputs(self.root, outputs), [])

    def test_check_outputs_detects_stale_resources_without_writing(self) -> None:
        pages = self.sample_pages()
        updates = {
            "index.html": datetime(2026, 12, 1, 12, 30, tzinfo=timezone.utc),
            "guide/index.html": datetime(2026, 12, 2, 8, 15, tzinfo=timezone.utc),
        }
        outputs = build_outputs(pages, updates)
        write_outputs(self.root, outputs)

        with (
            patch("scripts.update_site_discovery.discover_pages", return_value=pages),
            patch(
                "scripts.update_site_discovery.latest_dependency_update",
                side_effect=lambda _root, dependencies, _ref: updates[dependencies[0]],
            ),
        ):
            self.assertEqual(check_outputs(self.root), [])
            (self.root / "feed.xml").write_text("stale feed", encoding="utf-8")
            before = {
                path: (self.root / path).read_text(encoding="utf-8")
                for path in outputs
            }
            self.assertEqual(check_outputs(self.root), ["feed.xml"])
            after = {
                path: (self.root / path).read_text(encoding="utf-8")
                for path in outputs
            }

        self.assertEqual(after, before)

    def test_check_outputs_reports_missing_resources(self) -> None:
        pages = self.sample_pages()
        updates = {
            "index.html": datetime(2026, 12, 1, 12, 30, tzinfo=timezone.utc),
            "guide/index.html": datetime(2026, 12, 2, 8, 15, tzinfo=timezone.utc),
        }
        outputs = build_outputs(pages, updates)
        write_outputs(self.root, outputs)
        (self.root / "sitemap.txt").unlink()

        with (
            patch("scripts.update_site_discovery.discover_pages", return_value=pages),
            patch(
                "scripts.update_site_discovery.latest_dependency_update",
                side_effect=lambda _root, dependencies, _ref: updates[dependencies[0]],
            ),
        ):
            self.assertEqual(check_outputs(self.root), ["sitemap.txt"])

    def test_latest_git_timestamp_tracks_any_dependency(self) -> None:
        (self.root / "index.html").write_text("<title>Home</title>", encoding="utf-8")
        (self.root / "release.json").write_text('{"version":1}', encoding="utf-8")
        subprocess.run(
            ["git", "-c", "init.defaultBranch=main", "init"],
            cwd=self.root,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "Test User"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"],
            cwd=self.root,
            check=True,
        )
        env = os.environ.copy()
        env.update(
            {
                "GIT_AUTHOR_DATE": "2026-12-01T10:00:00+00:00",
                "GIT_COMMITTER_DATE": "2026-12-01T10:00:00+00:00",
            }
        )
        subprocess.run(
            ["git", "add", "index.html", "release.json"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "commit", "-m", "Initial site"],
            cwd=self.root,
            env=env,
            check=True,
            capture_output=True,
        )

        first = latest_dependency_update(
            self.root,
            ("index.html", "release.json"),
        )
        self.assertEqual(first.isoformat(), "2026-12-01T10:00:00+00:00")

        (self.root / "release.json").write_text('{"version":2}', encoding="utf-8")
        env.update(
            {
                "GIT_AUTHOR_DATE": "2026-12-03T14:00:00+00:00",
                "GIT_COMMITTER_DATE": "2026-12-03T14:00:00+00:00",
            }
        )
        subprocess.run(["git", "add", "release.json"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "commit", "-m", "Update release metadata"],
            cwd=self.root,
            env=env,
            check=True,
            capture_output=True,
        )
        second = latest_dependency_update(
            self.root,
            ("index.html", "release.json"),
        )
        self.assertEqual(second.isoformat(), "2026-12-03T14:00:00+00:00")


if __name__ == "__main__":
    unittest.main()
