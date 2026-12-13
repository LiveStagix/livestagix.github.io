"""Select IndexNow URLs affected by changed website source files."""

from __future__ import annotations

import argparse
from pathlib import PurePosixPath
import posixpath
from pathlib import Path

from scripts.site_pages import SiteDiscoveryError, discover_pages


def affected_page_urls(
    root: Path,
    changed_paths: set[str],
    *,
    all_pages: bool = False,
) -> list[str]:
    """Return discovered page URLs whose source/dependencies changed."""
    pages = discover_pages(root)
    if all_pages:
        return [page.url for page in pages]

    normalized_paths: set[str] = set()
    for changed_path in changed_paths:
        value = changed_path.strip().replace("\\", "/")
        if not value:
            continue
        if value.startswith("/") or PurePosixPath(value).is_absolute():
            raise SiteDiscoveryError(f"Changed path must be repository-relative: {value!r}.")
        normalized = posixpath.normpath(value)
        if normalized in {".", ".."} or normalized.startswith("../"):
            raise SiteDiscoveryError(f"Changed path escapes the repository: {value!r}.")
        normalized_paths.add(normalized)

    return [
        page.url
        for page in pages
        if normalized_paths.intersection(page.dependencies)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Print discovered page URLs affected by changed repository files."
    )
    parser.add_argument(
        "--changed-files",
        default="",
        help="Newline-separated repository-relative paths from the Git diff.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Print every discovered page URL.",
    )
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()

    changed_paths = set(args.changed_files.splitlines())
    try:
        for url in affected_page_urls(args.root, changed_paths, all_pages=args.all):
            print(url)
    except SiteDiscoveryError as exc:
        parser.exit(1, f"IndexNow URL selection failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
