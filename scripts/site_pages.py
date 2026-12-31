"""Shared discovery and dependency analysis for LiveStagix website pages.

This module deliberately uses only the Python standard library. It reads source
files and returns structured records; it never writes website files.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit, urlunsplit
import posixpath
import re


PUBLIC_ORIGIN = "https://livestagix.devdas74.com"
FRONT_MATTER_DELIMITER = "---"
EXCLUDED_DIRS = {"vendor", "node_modules"}
ASSET_ATTRIBUTES = {
    "script": ("src",),
    "img": ("src",),
    "source": ("src",),
    "video": ("src", "poster"),
    "audio": ("src",),
    "track": ("src",),
    "input": ("src",),
    "link": ("href",),
}


class SiteDiscoveryError(ValueError):
    """Raised when source cannot be mapped to a safe, unambiguous page record."""


@dataclass(frozen=True)
class Page:
    source: str
    url: str
    title: str
    description: str
    stylesheets: tuple[str, ...]
    dependencies: tuple[str, ...]
    title_declarations: tuple[str, ...] = ()


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_declarations: list[str] = []
        self.current_title_parts: list[str] = []
        self.in_title = False
        self.description = ""
        self.description_seen = False
        self.stylesheets: list[str] = []
        self.asset_refs: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value for key, value in attrs}
        if tag.lower() == "title":
            self.in_title = True
            self.current_title_parts = []
        if tag.lower() == "meta" and (values.get("name") or "").lower() == "description":
            value = values.get("content") or ""
            if self.description_seen and value.strip() != self.description:
                raise SiteDiscoveryError("Conflicting meta description declarations.")
            self.description = value.strip()
            self.description_seen = True
        if tag.lower() == "link":
            rel = (values.get("rel") or "").lower().split()
            href = values.get("href")
            if href and ("stylesheet" in rel or ("preload" in rel and (values.get("as") or "").lower() == "style")):
                self.stylesheets.append(href.strip())
            resource_relations = {
                "stylesheet",
                "preload",
                "icon",
                "shortcut",
                "apple-touch-icon",
                "manifest",
                "mask-icon",
            }
            if not resource_relations.intersection(rel):
                return
        for attribute in ASSET_ATTRIBUTES.get(tag.lower(), ()):
            value = values.get(attribute)
            if value:
                self.asset_refs.append((attribute, value.strip()))

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False
            self.title_declarations.append(" ".join(" ".join(self.current_title_parts).split()))
            self.current_title_parts = []

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.current_title_parts.append(data)

    @property
    def title(self) -> str:
        return self.title_declarations[0] if self.title_declarations else ""


def _read_text(root: Path, relative: str) -> str:
    path = root / relative
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise SiteDiscoveryError(f"Cannot read {relative}: {exc}") from exc


def _front_matter(source: str, path: str) -> tuple[dict[str, object], str]:
    if not source.startswith("---"):
        return {}, source
    lines = source.splitlines()
    if not lines or lines[0].strip() != FRONT_MATTER_DELIMITER:
        return {}, source
    closing = next(
        (index for index in range(1, len(lines)) if lines[index].strip() == FRONT_MATTER_DELIMITER),
        None,
    )
    if closing is None:
        raise SiteDiscoveryError(f"{path}: front matter has no closing delimiter.")

    values: dict[str, object] = {}
    index = 1
    while index < closing:
        line = lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*?)\s*", line)
        if not match:
            raise SiteDiscoveryError(f"{path}: unsupported front matter syntax on line {index + 1}.")
        key, raw = match.groups()
        if key in values:
            raise SiteDiscoveryError(f"{path}: duplicate front matter field {key!r}.")
        if key == "lastmod_dependencies":
            if raw:
                raise SiteDiscoveryError(
                    f"{path}: lastmod_dependencies must use a YAML block list."
                )
            items: list[str] = []
            index += 1
            while index < closing and (lines[index].startswith("  - ") or lines[index].startswith("  -")):
                item = lines[index][3:].strip()
                if not item:
                    raise SiteDiscoveryError(f"{path}: empty lastmod dependency.")
                if item[:1] in {"'", '"'}:
                    if len(item) < 2 or item[-1] != item[0]:
                        raise SiteDiscoveryError(f"{path}: malformed quoted dependency {item!r}.")
                    item = item[1:-1]
                if any(token in item for token in ("{{", "}}", "{%", "%}")):
                    raise SiteDiscoveryError(f"{path}: Liquid is not allowed in dependencies.")
                items.append(item)
                index += 1
            values[key] = items
            continue
        if raw.startswith(("[", "{")) or "{{" in raw or "{%" in raw:
            raise SiteDiscoveryError(f"{path}: unsupported value for front matter field {key!r}.")
        if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in {"'", '"'}:
            raw = raw[1:-1]
        values[key] = raw
        index += 1

    body = "\n".join(lines[closing + 1 :])
    return values, body


def _validate_repo_path(value: str, context: str) -> str:
    value = value.replace("\\", "/")
    if not value or value.startswith("/") or re.match(r"^[A-Za-z]:", value):
        raise SiteDiscoveryError(f"{context}: path must be repository-relative: {value!r}.")
    normalized = posixpath.normpath(value)
    if normalized in {".", ".."} or normalized.startswith("../"):
        raise SiteDiscoveryError(f"{context}: path escapes the repository: {value!r}.")
    return normalized


def _encode_url_path(value: str, preserve_escapes: bool = False) -> str:
    """Percent-encode URL path segments, optionally preserving valid escapes."""
    safe = "!$&'()*+,;=:@-._~"
    encoded_segments = []
    for segment in value.split("/"):
        encoded = quote(segment, safe=safe)
        if preserve_escapes:
            encoded = re.sub(r"%25([0-9A-Fa-f]{2})", r"%\1", encoded)
        encoded_segments.append(encoded)
    return "/".join(encoded_segments)


def _permalink_url(path: str, front: dict[str, object]) -> str:
    permalink = front.get("permalink")
    if permalink is None:
        if path == "index.html":
            return "/"
        if path.endswith("/index.html"):
            return "/" + _encode_url_path(path[: -len("index.html")])
        return "/" + _encode_url_path(path)
    if not isinstance(permalink, str):
        raise SiteDiscoveryError(f"{path}: permalink must be a simple string.")
    value = permalink.strip()
    if (
        not value.startswith("/")
        or value.startswith("//")
        or "//" in value
        or "://" in value
        or "?" in value
        or "#" in value
        or "{{" in value
        or "{%" in value
        or "\\" in value
    ):
        raise SiteDiscoveryError(f"{path}: unsupported permalink {value!r}.")
    parts = value.split("/")
    if any(part in {".", ".."} for part in parts):
        raise SiteDiscoveryError(f"{path}: permalink traversal is not allowed.")
    if value.endswith("/index.html"):
        value = value[: -len("index.html")]
    if not value.endswith("/") and not PurePosixPath(value).suffix:
        value += "/"
    return _encode_url_path(value, preserve_escapes=True)


def _eligible_html(root: Path, errors: list[str] | None = None) -> list[str]:
    found: list[str] = []
    for path in root.rglob("*.html"):
        relative = path.relative_to(root).as_posix()
        parts = PurePosixPath(relative).parts
        if any(part.startswith(".") or part.startswith("_") for part in parts):
            continue
        if any(part in EXCLUDED_DIRS for part in parts[:-1]):
            continue
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            message = f"Cannot read {relative}: {exc}"
            if errors is None:
                raise SiteDiscoveryError(message) from exc
            errors.append(message)
            continue
        if source.startswith("---"):
            found.append(relative)
    return sorted(found)


def _resolve_local_file(root: Path, page_path: str, reference: str, context: str) -> str | None:
    value = reference.strip()
    if not value or value.startswith("#"):
        return None
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith("//"):
        return None
    raw_path = unquote(parsed.path)
    if not raw_path:
        return None
    if raw_path.startswith("/"):
        candidate = raw_path.lstrip("/")
    else:
        candidate = posixpath.join(posixpath.dirname(page_path), raw_path)
    normalized = _validate_repo_path(candidate, context)
    if not (root / normalized).is_file():
        raise SiteDiscoveryError(f"{context}: referenced local file does not exist: {normalized}.")
    return normalized


def _include_name(value: str) -> str:
    name = value.strip().strip("'\"")
    parts = name.split("/")
    if (
        not name
        or name.startswith("/")
        or "\\" in name
        or any(part in {"", ".", ".."} for part in parts)
        or any(token in name for token in ("{{", "}}", "{%", "%}"))
    ):
        raise SiteDiscoveryError(f"Unsupported Liquid include path: {name!r}.")
    return name


def _include_dependencies(
    root: Path,
    include_name: str,
    stack: tuple[str, ...],
    page_path: str,
) -> set[str]:
    include_path = _validate_repo_path(posixpath.join("_includes", include_name), "Liquid include")
    if not include_path.startswith("_includes/"):
        raise SiteDiscoveryError(f"Liquid include escapes _includes/: {include_name!r}.")
    if include_path in stack:
        chain = " -> ".join((*stack, include_path))
        raise SiteDiscoveryError(f"Liquid include cycle: {chain}.")
    if not (root / include_path).is_file():
        raise SiteDiscoveryError(f"Missing Liquid include: {include_path}.")
    source = _read_text(root, include_path)
    dependencies = {include_path}
    parser = _PageParser()
    parser.feed(source)
    parser.close()
    for attribute, reference in parser.asset_refs:
        resolved = _resolve_local_file(root, page_path, reference, f"{include_path} {attribute}")
        if resolved:
            dependencies.add(resolved)
    for match in re.finditer(r"{%\s*include\s+([^%]+?)\s*%}", source):
        name = _include_name(match.group(1))
        dependencies.update(
            _include_dependencies(root, name, (*stack, include_path), page_path)
        )
    return dependencies

def analyze_page(root: Path, page_path: str) -> Page:
    root = root.resolve()
    page_path = _validate_repo_path(page_path, "page")
    source = _read_text(root, page_path)
    front, body = _front_matter(source, page_path)
    if not front:
        raise SiteDiscoveryError(f"{page_path}: page is missing supported Jekyll front matter.")

    parser = _PageParser()
    parser.feed(body)
    parser.close()
    dependencies = {page_path}
    for match in re.finditer(r"{%\s*include\s+([^%]+?)\s*%}", body):
        name = _include_name(match.group(1))
        dependencies.update(_include_dependencies(root, name, (), page_path))

    for attribute, reference in parser.asset_refs:
        resolved = _resolve_local_file(root, page_path, reference, f"{page_path} {attribute}")
        if resolved:
            dependencies.add(resolved)

    explicit = front.get("lastmod_dependencies", [])
    if not isinstance(explicit, list):
        raise SiteDiscoveryError(f"{page_path}: lastmod_dependencies must be a block list.")
    for item in explicit:
        if not isinstance(item, str):
            raise SiteDiscoveryError(f"{page_path}: dependency entries must be strings.")
        dependency = _validate_repo_path(item, f"{page_path} lastmod_dependencies")
        if not (root / dependency).is_file():
            raise SiteDiscoveryError(f"{page_path}: declared dependency does not exist: {dependency}.")
        dependencies.add(dependency)

    stylesheets = tuple(parser.stylesheets)
    return Page(
        source=page_path,
        url=PUBLIC_ORIGIN + _permalink_url(page_path, front),
        title=parser.title,
        title_declarations=tuple(parser.title_declarations),
        description=parser.description,
        stylesheets=stylesheets,
        dependencies=tuple(sorted(dependencies)),
    )


def discover_pages_with_errors(root: Path) -> tuple[list[Page], list[str]]:
    """Discover valid pages while collecting independent source and URL errors."""
    root = Path(root).resolve()
    pages: list[Page] = []
    errors: list[str] = []

    eligible_paths = _eligible_html(root, errors)

    for page_path in eligible_paths:
        try:
            pages.append(analyze_page(root, page_path))
        except SiteDiscoveryError as exc:
            errors.append(str(exc))

    by_url: dict[str, str] = {}
    for page in pages:
        previous = by_url.get(page.url)
        if previous:
            errors.append(
                f"Public URL collision: {page.url} is produced by {previous} and {page.source}."
            )
        else:
            by_url[page.url] = page.source

    return sorted(pages, key=lambda page: page.url), errors


def discover_pages(root: Path) -> list[Page]:
    """Discover pages strictly, raising one combined error after inspecting all pages."""
    pages, errors = discover_pages_with_errors(root)
    if errors:
        raise SiteDiscoveryError("\n".join(errors))
    return pages


def stylesheet_references(page: Page) -> tuple[str, ...]:
    """Return stylesheet and style-preload references from a discovered page."""
    return page.stylesheets


def _replace_version(reference: str, version: str) -> str:
    parts = urlsplit(reference)
    matches = list(re.finditer(r"(?:^|&)v=[^&]*", parts.query))
    if len(matches) != 1:
        raise SiteDiscoveryError(
            f"Stylesheet reference must contain exactly one v query parameter: {reference!r}."
        )
    query = re.sub(
        r"(^|&)v=[^&]*",
        lambda match: match.group(1) + "v=" + version,
        parts.query,
        count=1,
    )
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))


def update_stylesheet_references(
    root: Path,
    page: Page,
    source: str,
    version: str,
) -> str:
    """Update every unambiguous local styles.css link/preload in one page."""
    if not version or any(character in version for character in "&?#"):
        raise SiteDiscoveryError(f"Invalid stylesheet version value: {version!r}.")

    expected = [
        reference
        for reference in page.stylesheets
        if _resolve_local_file(root, page.source, reference, page.source) == "styles.css"
    ]
    seen = 0
    link_pattern = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
    href_pattern = re.compile(
        r"""(?P<prefix>\bhref\s*=\s*)(?P<quote>["'])(?P<value>.*?)(?P=quote)""",
        re.IGNORECASE | re.DOTALL,
    )

    def update_tag(tag_match: re.Match[str]) -> str:
        nonlocal seen
        tag = tag_match.group(0)
        rel_match = re.search(r"""\brel\s*=\s*(["'])(.*?)\1""", tag, re.IGNORECASE)
        if not rel_match:
            return tag
        relations = rel_match.group(2).lower().split()
        is_stylesheet = "stylesheet" in relations
        is_style_preload = (
            "preload" in relations
            and re.search(r"""\bas\s*=\s*(["'])style\1""", tag, re.IGNORECASE)
        )
        if not (is_stylesheet or is_style_preload):
            return tag
        href_match = href_pattern.search(tag)
        if not href_match:
            return tag
        reference = unescape(href_match.group("value"))
        resolved = _resolve_local_file(root, page.source, reference, page.source)
        if resolved != "styles.css":
            return tag
        seen += 1
        updated = escape(_replace_version(reference, version), quote=True)
        start, end = href_match.span("value")
        return tag[:start] + updated + tag[end:]

    updated_source = link_pattern.sub(update_tag, source)
    if seen != len(expected):
        raise SiteDiscoveryError(
            f"{page.source}: found {seen} updatable styles.css references, "
            f"but discovery identified {len(expected)}."
        )
    return updated_source
