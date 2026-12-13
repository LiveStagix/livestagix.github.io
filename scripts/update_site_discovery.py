"""Generate LiveStagix sitemap and feed resources from discovered page sources."""

from __future__ import annotations

from datetime import datetime, timezone
import argparse
from email.utils import format_datetime
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from scripts.site_pages import PUBLIC_ORIGIN, Page, SiteDiscoveryError, discover_pages


SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
ATOM_NAMESPACE = "http://www.w3.org/2005/Atom"


def latest_dependency_update(
    root: Path,
    dependencies: tuple[str, ...],
    git_ref: str = "HEAD",
) -> datetime:
    """Return the latest Git committer timestamp affecting any dependency."""
    if not dependencies:
        raise SiteDiscoveryError("A page has no last-modified dependencies.")
    result = subprocess.run(
        ["git", "log", "-1", "--format=%cI", git_ref, "--", *dependencies],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    value = result.stdout.strip()
    if not value:
        raise SiteDiscoveryError(
            "Git history contains no modification date for dependencies: "
            + ", ".join(dependencies)
        )
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SiteDiscoveryError(f"Git returned an invalid timestamp: {value!r}.") from exc
    if timestamp.tzinfo is None:
        raise SiteDiscoveryError(f"Git returned a timezone-free timestamp: {value!r}.")
    return timestamp


def _xml_bytes(element: ET.Element) -> str:
    ET.indent(element, space="  ")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        + ET.tostring(element, encoding="unicode")
        + "\n"
    )


def _validate_feed_titles(pages: list[Page]) -> None:
    """Keep invalid title metadata out of generated sitemap/feed resources."""
    for page in pages:
        declarations = page.title_declarations or (page.title,)
        normalized = {" ".join(value.split()).casefold() for value in declarations}
        if not any(value.strip() for value in declarations):
            raise SiteDiscoveryError(f"{page.source}: missing HTML title.")
        if len(normalized) > 1:
            raise SiteDiscoveryError(f"{page.source}: conflicting HTML title declarations.")


def build_outputs(
    pages: list[Page],
    updates: dict[str, datetime],
) -> dict[str, str]:
    """Build all four public discovery resources without writing files."""
    _validate_feed_titles(pages)
    expected_sources = {page.source for page in pages}
    if set(updates) != expected_sources:
        raise SiteDiscoveryError("Every discovered page must have exactly one last-modified timestamp.")

    for page in pages:
        value = updates[page.source]
        if value.tzinfo is None:
            raise SiteDiscoveryError(f"{page.source}: last-modified timestamp has no timezone.")

    ordered_pages = sorted(pages, key=lambda page: page.url)
    ET.register_namespace("", SITEMAP_NAMESPACE)
    sitemap = ET.Element(f"{{{SITEMAP_NAMESPACE}}}urlset")
    for page in ordered_pages:
        entry = ET.SubElement(sitemap, f"{{{SITEMAP_NAMESPACE}}}url")
        ET.SubElement(entry, f"{{{SITEMAP_NAMESPACE}}}loc").text = page.url
        ET.SubElement(entry, f"{{{SITEMAP_NAMESPACE}}}lastmod").text = (
            updates[page.source].date().isoformat()
        )
    sitemap_content = _xml_bytes(sitemap)

    ET.register_namespace("", ATOM_NAMESPACE)
    atom_tag = lambda name: f"{{{ATOM_NAMESPACE}}}{name}"
    feed_url = PUBLIC_ORIGIN + "/feed.xml"
    home_url = PUBLIC_ORIGIN + "/"
    feed = ET.Element(
        atom_tag("feed"),
        {"{http://www.w3.org/XML/1998/namespace}lang": "en"},
    )
    ET.SubElement(feed, atom_tag("id")).text = feed_url
    ET.SubElement(feed, atom_tag("title")).text = "LiveStagix Website"
    latest_update = max(
        updates[page.source].astimezone(timezone.utc) for page in ordered_pages
    )
    latest_text = (
        latest_update.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    )
    ET.SubElement(feed, atom_tag("updated")).text = latest_text

    author = ET.SubElement(feed, atom_tag("author"))
    ET.SubElement(author, atom_tag("name")).text = "LiveStagix"
    ET.SubElement(author, atom_tag("uri")).text = home_url
    ET.SubElement(
        feed,
        atom_tag("link"),
        {
            "rel": "self",
            "type": "application/atom+xml",
            "href": feed_url,
        },
    )
    ET.SubElement(
        feed,
        atom_tag("link"),
        {
            "rel": "alternate",
            "type": "text/html",
            "href": home_url,
        },
    )
    ET.SubElement(
        feed,
        atom_tag("generator"),
        {"uri": "https://github.com/LiveStagix/livestagix.github.io"},
    ).text = "LiveStagix website"

    for page in ordered_pages:
        entry = ET.SubElement(feed, atom_tag("entry"))
        ET.SubElement(entry, atom_tag("id")).text = page.url
        ET.SubElement(entry, atom_tag("title")).text = page.title
        updated = updates[page.source].astimezone(timezone.utc)
        ET.SubElement(entry, atom_tag("updated")).text = (
            updated.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        )
        ET.SubElement(
            entry,
            atom_tag("link"),
            {
                "rel": "alternate",
                "type": "text/html",
                "href": page.url,
            },
        )
        ET.SubElement(entry, atom_tag("summary")).text = page.description

    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "LiveStagix Website"
    ET.SubElement(channel, "link").text = home_url
    ET.SubElement(channel, "description").text = "Official pages of the LiveStagix website."
    ET.SubElement(channel, "lastBuildDate").text = format_datetime(latest_update)
    for page in ordered_pages:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = page.title
        ET.SubElement(item, "link").text = page.url
        ET.SubElement(item, "guid", {"isPermaLink": "true"}).text = page.url
        ET.SubElement(item, "description").text = page.description
        ET.SubElement(
            item,
            "pubDate",
        ).text = format_datetime(updates[page.source].astimezone(timezone.utc))

    return {
        "sitemap.xml": sitemap_content,
        "feed.xml": _xml_bytes(feed),
        "rss.xml": _xml_bytes(rss),
        "sitemap.txt": "".join(page.url + "\n" for page in ordered_pages),
    }


def write_outputs(root: Path, outputs: dict[str, str]) -> list[str]:
    """Write only generated resources whose content has changed."""
    changed: list[str] = []
    for relative, content in outputs.items():
        path = root / relative
        original = path.read_text(encoding="utf-8") if path.is_file() else None
        if original == content:
            continue
        path.write_text(content, encoding="utf-8", newline="")
        changed.append(relative)
    return changed


def generate(root: Path, git_ref: str = "HEAD") -> list[str]:
    """Discover pages, calculate their dependency dates, and update outputs."""
    root = Path(root).resolve()
    pages = discover_pages(root)
    if not pages:
        raise SiteDiscoveryError("No published front-matter HTML pages were discovered.")
    _validate_feed_titles(pages)
    updates = {
        page.source: latest_dependency_update(root, page.dependencies, git_ref)
        for page in pages
    }
    return write_outputs(root, build_outputs(pages, updates))


def check_outputs(root: Path, git_ref: str = "HEAD") -> list[str]:
    """Return generated resources that are missing or differ, without writing."""
    root = Path(root).resolve()
    pages = discover_pages(root)
    if not pages:
        raise SiteDiscoveryError("No published front-matter HTML pages were discovered.")
    updates = {
        page.source: latest_dependency_update(root, page.dependencies, git_ref)
        for page in pages
    }
    expected = build_outputs(pages, updates)
    stale: list[str] = []
    for relative, content in expected.items():
        path = root / relative
        try:
            actual = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            stale.append(relative)
            continue
        except (OSError, UnicodeError) as exc:
            raise SiteDiscoveryError(f"Cannot read generated resource {relative}: {exc}") from exc
        if actual != content:
            stale.append(relative)
    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify generated resources without changing any files",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    if args.check:
        stale = check_outputs(root)
        if stale:
            print("Generated discovery resources are out of date:")
            for path in stale:
                print(f" - {path}")
            return 1
        print("All generated discovery resources match the discovered pages and Git dates.")
        return 0

    changed = generate(root)
    if changed:
        print("Updated generated discovery resources:")
        for path in changed:
            print(f" - {path}")
    else:
        print("All generated discovery resources are already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
