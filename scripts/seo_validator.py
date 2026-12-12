"""Read-only technical SEO validation for the LiveStagix website."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

from scripts.site_pages import (
    PUBLIC_ORIGIN,
    Page,
    discover_pages_with_errors,
)


SITEMAP_NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
EXPECTED_SITEMAP = PUBLIC_ORIGIN + "/sitemap.xml"


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    source: str
    message: str


class _SEOParser(HTMLParser):
    """Collect the HTML signals used by the technical validator."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.titles: list[str] = []
        self._title_parts: list[str] = []
        self._in_title = False
        self.meta_descriptions: list[str] = []
        self.robots: list[str] = []
        self.social: dict[str, list[str]] = {}
        self.canonicals: list[str] = []
        self.json_ld: list[str] = []
        self.h1_count = 0
        self.images_without_alt = 0
        self.language = ""
        self._in_json_ld = False
        self._json_ld_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value for key, value in attrs}
        tag = tag.lower()

        if tag == "html":
            self.language = (values.get("lang") or "").strip()

        if tag == "title":
            self._in_title = True
            self._title_parts = []

        if tag == "h1":
            self.h1_count += 1

        if tag == "img" and "alt" not in values:
            self.images_without_alt += 1

        if tag == "meta":
            name = (values.get("name") or "").strip().lower()
            prop = (values.get("property") or "").strip().lower()
            value = (values.get("content") or "").strip()
            if name == "description":
                self.meta_descriptions.append(value)
            elif name in {"robots", "googlebot", "bingbot"}:
                self.robots.append(value)
            if prop.startswith("og:"):
                self.social.setdefault(prop, []).append(value)
            if name.startswith("twitter:"):
                self.social.setdefault(name, []).append(value)

        if tag == "link":
            relations = (values.get("rel") or "").lower().split()
            if "canonical" in relations:
                self.canonicals.append((values.get("href") or "").strip())

        if tag == "script" and (values.get("type") or "").strip().lower() == "application/ld+json":
            self._in_json_ld = True
            self._json_ld_parts = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title" and self._in_title:
            self._in_title = False
            self.titles.append(" ".join(" ".join(self._title_parts).split()))
            self._title_parts = []
        if tag == "script" and self._in_json_ld:
            self._in_json_ld = False
            self.json_ld.append("".join(self._json_ld_parts).strip())
            self._json_ld_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)
        if self._in_json_ld:
            self._json_ld_parts.append(data)


def _finding(severity: str, code: str, source: str, message: str) -> Finding:
    return Finding(severity, code, source, message)


def _normalized(value: str) -> str:
    return " ".join(value.split()).casefold()


def _valid_absolute_url(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.netloc)
            and not parsed.username
            and not parsed.password
            and not any(character.isspace() for character in value)
        )
    except ValueError:
        return False


def _inspect_page(root: Path, page: Page) -> list[Finding]:
    findings: list[Finding] = []
    parser = _SEOParser()
    source = page.source

    try:
        parser.feed((root / source).read_text(encoding="utf-8"))
        parser.close()
    except (OSError, UnicodeError, ValueError) as exc:
        return [_finding("ERROR", "E00", source, f"Cannot inspect HTML: {exc}")]

    titles = parser.titles
    nonempty_titles = [title for title in titles if title]
    if not nonempty_titles:
        findings.append(
            _finding("ERROR", "E01", source, "The page has no non-empty title element.")
        )
    if len({_normalized(title) for title in titles}) > 1:
        findings.append(
            _finding("ERROR", "E02", source, "The page contains conflicting title declarations.")
        )
    if (
        nonempty_titles
        and len({_normalized(title) for title in nonempty_titles}) == 1
        and len(nonempty_titles[0]) > 60
    ):
        findings.append(
            _finding(
                "WARNING",
                "W05",
                source,
                "The page title exceeds the 60-character diagnostic heuristic.",
            )
        )

    canonical_values = parser.canonicals
    if not canonical_values:
        findings.append(
            _finding("WARNING", "W08", source, "The page has no canonical link declaration.")
        )
    elif len(canonical_values) != 1:
        findings.append(
            _finding(
                "ERROR",
                "E03",
                source,
                "The page must contain exactly one canonical declaration.",
            )
        )
    else:
        canonical = canonical_values[0]
        if not _valid_absolute_url(canonical):
            findings.append(
                _finding("ERROR", "E03", source, f"Malformed canonical URL: {canonical!r}.")
            )
        elif canonical != page.url:
            findings.append(
                _finding(
                    "ERROR",
                    "E03",
                    source,
                    f"Canonical URL {canonical!r} does not match expected URL {page.url!r}.",
                )
            )

    for directive_group in parser.robots:
        directives = {
            item.strip().lower().split(":", 1)[0]
            for item in directive_group.replace(",", " ").split()
            if item.strip()
        }
        if "noindex" in directives or "none" in directives:
            findings.append(
                _finding("ERROR", "E04", source, "A robots meta directive prohibits indexing.")
            )
            break

    descriptions = [value for value in parser.meta_descriptions if value]
    if not descriptions:
        findings.append(
            _finding("WARNING", "W01", source, "The page has no non-empty meta description.")
        )
    elif len(descriptions[0]) < 25 or len(descriptions[0]) > 160:
        findings.append(
            _finding(
                "WARNING",
                "W04",
                source,
                (
                    f"Meta description length is {len(descriptions[0])}; "
                    "the diagnostic range is 25–160 characters."
                ),
            )
        )

    required_open_graph = (
        "og:title",
        "og:type",
        "og:description",
        "og:image",
        "og:url",
    )
    if any(
        not any(value for value in parser.social.get(name, []))
        for name in required_open_graph
    ):
        findings.append(
            _finding("WARNING", "W06", source, "Open Graph metadata is missing or incomplete.")
        )

    required_twitter = (
        "twitter:card",
        "twitter:title",
        "twitter:description",
        "twitter:image",
    )
    if any(
        not any(value for value in parser.social.get(name, []))
        for name in required_twitter
    ):
        findings.append(
            _finding("WARNING", "W07", source, "Twitter/X Card metadata is missing or incomplete.")
        )

    for block_number, block in enumerate(parser.json_ld, start=1):
        try:
            json.loads(block)
        except (json.JSONDecodeError, TypeError) as exc:
            findings.append(
                _finding(
                    "WARNING",
                    "W09",
                    source,
                    f"JSON-LD block {block_number} is invalid JSON: {exc}",
                )
            )

    if parser.h1_count == 0:
        findings.append(_finding("WARNING", "W10", source, "The page has no H1 element."))
    if parser.images_without_alt:
        findings.append(
            _finding(
                "WARNING",
                "W11",
                source,
                f"{parser.images_without_alt} image element(s) have no alt attribute.",
            )
        )
    if not parser.language:
        findings.append(
            _finding("WARNING", "W12", source, "The HTML language declaration is missing or empty.")
        )

    return findings


def _check_duplicate_metadata(pages: list[Page]) -> list[Finding]:
    findings: list[Finding] = []
    titles: dict[str, list[str]] = {}
    descriptions: dict[str, list[str]] = {}

    for page in pages:
        if page.title.strip():
            titles.setdefault(_normalized(page.title), []).append(page.source)
        if page.description.strip():
            descriptions.setdefault(_normalized(page.description), []).append(page.source)

    for value, sources in titles.items():
        if len(sources) > 1:
            findings.append(
                _finding(
                    "WARNING",
                    "W02",
                    ", ".join(sources),
                    "The same page title is used on multiple pages.",
                )
            )
    for value, sources in descriptions.items():
        if len(sources) > 1:
            findings.append(
                _finding(
                    "WARNING",
                    "W03",
                    ", ".join(sources),
                    "The same meta description is used on multiple pages.",
                )
            )
    return findings


def _check_sitemap(root: Path, pages: list[Page]) -> list[Finding]:
    path = root / "sitemap.xml"
    try:
        tree = ET.parse(path)
    except (OSError, UnicodeError, ET.ParseError) as exc:
        return [_finding("ERROR", "E05", "sitemap.xml", f"Sitemap XML cannot be parsed: {exc}")]

    root_element = tree.getroot()
    expected_root = f"{{{SITEMAP_NAMESPACE}}}urlset"
    if root_element.tag != expected_root:
        return [
            _finding("ERROR", "E05", "sitemap.xml", "The document root is not a sitemap urlset.")
        ]

    findings: list[Finding] = []
    locations: list[str] = []
    for entry in root_element.findall(f"{{{SITEMAP_NAMESPACE}}}url"):
        location = entry.findtext(f"{{{SITEMAP_NAMESPACE}}}loc", default="").strip()
        if not location or not _valid_absolute_url(location):
            findings.append(
                _finding("ERROR", "E05", "sitemap.xml", f"Invalid sitemap location: {location!r}.")
            )
            continue
        parsed_location = urlsplit(location)
        expected_origin = urlsplit(PUBLIC_ORIGIN)
        if parsed_location.scheme != "https" or parsed_location.netloc != expected_origin.netloc:
            findings.append(
                _finding(
                    "ERROR",
                    "E07",
                    "sitemap.xml",
                    f"Sitemap URL is outside the expected site origin: {location!r}.",
                )
            )
        locations.append(location)

        lastmod = entry.findtext(f"{{{SITEMAP_NAMESPACE}}}lastmod")
        if lastmod:
            try:
                try:
                    date.fromisoformat(lastmod.strip())
                except ValueError:
                    datetime.fromisoformat(lastmod.strip().replace("Z", "+00:00"))
            except ValueError:
                findings.append(
                    _finding(
                        "ERROR",
                        "E05",
                        "sitemap.xml",
                        f"Invalid lastmod value for {location!r}: {lastmod!r}.",
                    )
                )

    duplicates = sorted(
        url for url, count in Counter(locations).items() if count > 1
    )
    if duplicates:
        findings.append(
            _finding(
                "ERROR",
                "E06",
                "sitemap.xml",
                "Duplicate sitemap URLs: " + ", ".join(duplicates),
            )
        )

    expected = {page.url for page in pages}
    actual = set(locations)
    missing = sorted(expected - actual)
    unexpected = sorted(actual - expected)
    if missing:
        findings.append(
            _finding(
                "ERROR",
                "E06",
                "sitemap.xml",
                "Missing discovered page URLs: " + ", ".join(missing),
            )
        )
    if unexpected:
        findings.append(
            _finding(
                "ERROR",
                "E06",
                "sitemap.xml",
                "Unexpected sitemap URLs: " + ", ".join(unexpected),
            )
        )
    return findings


def _robots_groups(text: str) -> tuple[list[tuple[list[str], list[tuple[str, str]]]], list[str]]:
    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    agents: list[str] = []
    rules: list[tuple[str, str]] = []
    sitemaps: list[str] = []

    def finish() -> None:
        nonlocal agents, rules
        if agents:
            groups.append((agents, rules))
        agents, rules = [], []

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "sitemap":
            if value:
                sitemaps.append(value)
            continue
        if key == "user-agent":
            if rules:
                finish()
            agents.append(value.lower())
        elif key in {"allow", "disallow"} and agents:
            rules.append((key, value))
    finish()
    return groups, sitemaps


def _robots_disallows(path: str, rules: list[tuple[str, str]]) -> bool:
    matches: list[tuple[int, bool]] = []
    for directive, pattern in rules:
        if not pattern:
            continue
        expression = "^" + re.escape(pattern).replace(r"\*", ".*")
        if pattern.endswith("$"):
            expression = expression[:-2] + "$"
        else:
            expression += ".*"
        if re.match(expression, path):
            matches.append((len(pattern.rstrip("$")), directive == "allow"))
    if not matches:
        return False
    longest = max(length for length, _ in matches)
    return not any(allowed for length, allowed in matches if length == longest)


def _check_robots(root: Path, pages: list[Page]) -> list[Finding]:
    path = root / "robots.txt"
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return [_finding("WARNING", "W13", "robots.txt", "robots.txt is missing or unreadable.")]

    groups, sitemaps = _robots_groups(text)
    findings: list[Finding] = []
    if EXPECTED_SITEMAP not in sitemaps:
        findings.append(
            _finding(
                "WARNING",
                "W13",
                "robots.txt",
                "robots.txt does not declare the primary sitemap URL.",
            )
        )

    wildcard_rules: list[tuple[str, str]] = []
    googlebot_rules: list[tuple[str, str]] = []
    bingbot_rules: list[tuple[str, str]] = []
    has_googlebot_group = False
    has_bingbot_group = False

    for agents, rules in groups:
        if "*" in agents:
            wildcard_rules.extend(rules)
        if "googlebot" in agents:
            has_googlebot_group = True
            googlebot_rules.extend(rules)
        if "bingbot" in agents:
            has_bingbot_group = True
            bingbot_rules.extend(rules)

    crawler_rules = [("general crawlers", wildcard_rules)]
    crawler_rules.append(
        ("Googlebot", googlebot_rules if has_googlebot_group else wildcard_rules)
    )
    crawler_rules.append(
        ("Bingbot", bingbot_rules if has_bingbot_group else wildcard_rules)
    )

    for page in pages:
        path_value = urlsplit(page.url).path or "/"
        blocked_by = [
            crawler
            for crawler, rules in crawler_rules
            if rules and _robots_disallows(path_value, rules)
        ]
        if blocked_by:
            findings.append(
                _finding(
                    "ERROR",
                    "E08",
                    page.source,
                    f"robots.txt disallows crawling this page path for: {', '.join(blocked_by)}.",
                )
            )

    return findings


def validate_site(root: Path) -> list[Finding]:
    """Validate discovered pages and local crawler resources without modifying files."""
    root = Path(root).resolve()
    pages, discovery_errors = discover_pages_with_errors(root)
    findings = [
        _finding("ERROR", "E00", "page discovery", message)
        for message in discovery_errors
    ]

    if not pages and not discovery_errors:
        findings.append(
            _finding("ERROR", "E00", "page discovery", "No published pages were discovered.")
        )

    for page in pages:
        findings.extend(_inspect_page(root, page))
    findings.extend(_check_duplicate_metadata(pages))
    findings.extend(_check_sitemap(root, pages))
    findings.extend(_check_robots(root, pages))
    return findings


def _write_summary(findings: list[Finding]) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    errors = [finding for finding in findings if finding.severity == "ERROR"]
    warnings = [finding for finding in findings if finding.severity == "WARNING"]
    lines = [
        "## Technical SEO validation",
        "",
        f"- Errors: **{len(errors)}**",
        f"- Warnings: **{len(warnings)}**",
        "",
        "| Severity | Check | Source | Finding |",
        "|---|---|---|---|",
    ]
    lines.extend(
        f"| {item.severity} | {item.code} | {item.source} | {item.message.replace('|', '&#124;')} |"
        for item in findings
    )
    with Path(summary_path).open("a", encoding="utf-8") as output:
        output.write("\n".join(lines) + "\n")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    findings = validate_site(root)
    for finding in findings:
        print(f"{finding.severity}: {finding.code}: {finding.source}: {finding.message}")

    errors = sum(finding.severity == "ERROR" for finding in findings)
    warnings = sum(finding.severity == "WARNING" for finding in findings)
    print(f"Technical SEO validation: {errors} error(s), {warnings} warning(s).")
    _write_summary(findings)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
