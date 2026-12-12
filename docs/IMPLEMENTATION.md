# Website Implementation Status

This document describes functionality observed in the repository source. It is a status reference, not a roadmap or a guarantee that external services are currently available.

## 1. Site foundation

**Implemented**

- Static website published through GitHub Pages from `main`.
- Five authored public pages: Home, User Guide, About, Privacy Policy, and Security & Integrity.
- Shared Jekyll/Liquid header, footer, and Clarity includes.
- Shared stylesheet and vanilla JavaScript.
- Responsive page layouts and navigation.
- Repository formatting configuration and automated source-format checks.

## 2. Public pages

### Home

**Implemented**

- Product overview and feature sections.
- Explanations of the media-to-wallpaper workflow.
- FAQ content.
- Google Play and direct APK distribution links.
- Release presentation driven by `release.json` and the public release metadata route.
- APK package selection for supported ABI choices, with a universal compatibility fallback when an appropriate package is unavailable.
- Release details including version, publication information, package size, and checksum presentation where metadata is available.

### User Guide

**Implemented**

The published guide includes instructions covering:

- Getting started and choosing media.
- Photo motion controls.
- Video enhancements and performance/quality settings.
- Crop, framing, and orientation.
- Media Tuner controls.
- Applying a wallpaper.
- Prepared media and local backup.
- Advanced settings, updates, diagnostics, privacy, and troubleshooting.

The guide is a user-facing product document. It is separate from this repository's developer and architecture documentation.

### About

**Implemented**

- Project and developer background.
- Product and app architecture overview.
- Privacy approach.
- Ownership and distribution information.
- Release verification and security information.
- Contact and support information.

### Privacy Policy

**Implemented**

- Published privacy information covering the app and website.
- Sections describing information handled by the app, local backup and diagnostics, third-party services and analytics, retention/deletion, permissions/security, and policy/contact information.

The policy page itself is the authoritative source for its current wording. This summary does not replace it.

### Security & Integrity

**Implemented in source**

- Selection of a package from the latest official release.
- Display of selected package metadata.
- Retrieval of the published SHA-256 checksum from GitHub release metadata or a checksum sidecar, followed by matching signing and VirusTotal records against that checksum. The page does not independently hash the downloaded APK file.
- Signing-certificate comparison against the trusted release certificate.
- VirusTotal report lookup and status presentation for the selected package.
- Links to official release information and the relevant report when available.

These checks depend on release assets, metadata, external services, and network availability. The presence of the UI or code does not mean every check has a successful result at every moment.

## 3. Shared browser behavior

**Implemented in `script.js`**

- Footer navigation disclosure behavior at the mobile breakpoint.
- Homepage phone-clock display.
- Latest release metadata loading and package-selection logic.
- Session-persisted APK selection where browser storage is available.
- Release link updates and checksum-copy interaction.
- Responsive primary navigation, including click and keyboard dismissal.
- In-page anchor behavior and reveal animations that account for reduced-motion preference.
- Custom overlay scrollbar with pointer and keyboard interaction.

Some page-specific behavior is implemented inline. The Security page's release verification is a notable example.

## 4. Distribution and release integration

**Implemented**

- Google Play listing link.
- Direct link to the latest official GitHub release.
- Release presentation based on repository metadata.
- Security page integration with the official release assets and verification data.

The website repository does not contain duplicate APK binaries. Official APK distribution is handled by `LiveStagix/LiveWP-Releases`.

## 5. Search, metadata, and feeds

**Present in the repository**

- Page titles, descriptions, canonical URLs, and social metadata.
- Structured data on the homepage and selected project pages.
- Crawler instructions in `robots.txt`.
- XML sitemap, sitemap index, and plain-text sitemap.
- Atom and RSS feeds.
- Search-engine verification files and IndexNow key resource.
- `llms.txt` for AI-system and reader orientation.

The existence of these files does not independently establish indexing, ranking, successful feed consumption, or search-engine acceptance.

## 6. Automation

**Implemented workflows**

- Source formatting and whitespace validation.
- Formatting diagnostics and a companion safe auto-format workflow.
- IndexNow notifications from the source-format workflow for relevant public page changes.
- Stylesheet content-hash version synchronization.
- Sitemap and Atom feed maintenance with last-modified dates derived from Git history. The current page paths, titles, and summaries are hardcoded; automatic discovery is planned but not implemented.

See [STRUCTURE.md](STRUCTURE.md#8-automation) for the workflow file names and responsibilities. Always inspect the workflow source before changing automation.

## 7. Documentation and maintenance observations

The following are maintenance observations from the repository review, not claims about user-facing runtime failures:

- The sitemap-maintenance workflow currently uses hardcoded page-path, title, and summary mappings. The stylesheet-cache workflow also hardcodes the five page paths and their stylesheet-link expectations. Both can become stale when pages are added, renamed, or removed; shared discovery should serve both page-aware maintenance tasks.
- The source-format and auto-format workflows also enumerate page paths, and the IndexNow step maps page paths to public URLs. These are adjacent workflow concerns, not part of the read-only SEO validator; assess them separately rather than silently expanding the validator change.
- The `pages-map.xml` file duplicates the current sitemap URL set with older dates. It is not referenced by `robots.txt`, and repository search found no in-repository consumer. Preserve it until its intended external consumer or compatibility role is understood.
- The current `llms.txt` lists four official website pages and omits the User Guide, although other repository resources include it. Its update should be handled as a separately scoped public-discovery change.
- `pages-map.xml` exists, but its consumer and maintenance process have not been established in this review. Do not remove or modify it without investigation.

## 8. Automatic page-discovery investigation

**Review date:** 2026-12-12

**Confirmed repository and publishing facts**

- The repository default branch is `main`, and GitHub Pages publishes the repository through its built-in Jekyll processing.
- The source tree contains no root `_config.yml` and no `.nojekyll` file.
- The five current content pages are `index.html`, `user-guide/index.html`, `about/index.html`, `privacy-policy/index.html`, and `security/index.html`. Each begins with a Jekyll front-matter block and currently uses `layout: null`.
- The root Google verification HTML file has no front matter. It is a static verification resource, not a content page.
- Jekyll processes files with valid front matter; files without front matter are copied as static files. GitHub Pages/Jekyll also applies default exclusions. See the Jekyll front-matter and GitHub Pages documentation.
- The current sitemap-maintenance workflow updates only `sitemap.xml` and `feed.xml`. `rss.xml` and `sitemap.txt` are static five-page lists. `sitemap-index.xml` is a stable pointer to the primary sitemap.
- `pages-map.xml` duplicates the current five sitemap URLs but has older dates. It is not declared in `robots.txt`; repository search found no in-repository consumer. Its external consumer, if any, remains unknown.

**Proposed shared discovery convention — not yet implemented**

- Treat HTML files with valid front matter as page candidates, subject to Jekyll's default exclusions and explicit non-content resource exclusions.
- Require new authored content pages to use front matter. Static verification/resource HTML without front matter remains outside the content-page inventory.
- Resolve ordinary page URLs from source paths; normalize `index.html` to the containing directory URL. Support simple static absolute `permalink` values and fail clearly on unsupported expressions or duplicate URLs.
- Parse each discovered page's actual HTML metadata for feed generation: use its document `<title>` and meta description rather than maintaining separate hardcoded title/summary maps. Do not invent fallback copy when metadata is absent.
- Keep source discovery independent from generated sitemap/feed files so a missing sitemap entry cannot hide a new page.
- Preserve Git-history last-modified dates. Shared includes and shared assets should affect the pages that actually use them; retain the homepage's `release.json` dependency through page-level dependency metadata or another generic dependency mechanism, not a page-URL mapping.
- Generate `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt` from the same discovered page set. Keep `sitemap-index.xml` as the stable pointer. Keep `llms.txt` editorial and manually curated.
- Do not remove or silently rewrite `pages-map.xml` until its purpose or external compatibility requirement is understood.
- Adapt the existing sitemap-maintenance workflow rather than creating a duplicate. Its push path filters must detect additions, edits, and deletions of HTML page sources without enumerating current page paths.
- Reuse the same discovery module in `sync-stylesheet-cache.yml`, which currently has a separate hardcoded page map. Keep source-format/auto-format and IndexNow changes separately scoped; they contain additional page-specific logic and need their own impact review.

**Proposed implementation structure**

- `scripts/site_pages.py` — shared page discovery, URL resolution, and page metadata extraction.
- `scripts/update_site_discovery.py` — generation and validation of sitemap/feed/list resources.
- `scripts/seo_validator.py` — read-only technical SEO checks.
- `tests/test_site_pages.py` and `tests/test_seo_validator.py` — standard-library unit tests with temporary fixtures.
- `.github/workflows/seo-validation.yml` — read-only validator workflow.
- Existing `.github/workflows/update-sitemap-lastmod.yml` and `.github/workflows/sync-stylesheet-cache.yml` — adapted to consume shared discovery, subject to approval.

**Status:** Investigation findings are confirmed. The discovery convention and implementation structure are proposals for review, not authorization to change website code or workflows.

## 9. Planned SEO tooling

**Status:** Approved in principle on 2026-12-12. Neither capability described below has been implemented. The details in this section are planned behavior, not current workflow functionality.

The SEO initiative has two complementary capabilities.

### 9.1 Technical SEO validator

**Purpose:** Detect technical SEO regressions in every automatically discovered published page and the site's primary discovery resources.

**Proposed files:**

- `scripts/seo_validator.py` — read-only validator using Python's standard library.
- `tests/test_seo_validator.py` — standard-library unit tests using temporary repository fixtures.
- `.github/workflows/seo-validation.yml` — dedicated GitHub Actions workflow.

**Page discovery design:**

- Discover eligible HTML page sources from repository contents; do not use a hardcoded list of current page paths.
- The repository has no `_config.yml` or `.nojekyll` file. All five current content pages begin with valid Jekyll front matter; the root Google verification HTML file has no front matter. Jekyll processes files with front matter and copies files without it as static files, so the discovery convention should treat front-matter HTML as page candidates rather than treating every `.html` file as a page.
- Respect Jekyll's default exclusions (including paths beginning with `_` or `.`, and `vendor`/`node_modules`) and explicitly exclude non-content resources where required. Do not add generic `drafts/` or asset-directory exclusions unless the repository's publishing convention establishes them.
- Support root and nested HTML pages. Normalize `index.html` sources to their directory URL. Support simple, static absolute `permalink` values; reject unsupported or ambiguous permalink expressions instead of guessing. Detect duplicate resolved public URLs.
- Treat a newly added eligible front-matter page as part of validation automatically. Renames and removals must naturally update the discovered set.
- Discover from source independently, then compare the result with `sitemap.xml`; never use the sitemap as the only discovery source.
- Centralize discovery and test root pages, nested index pages, standalone HTML pages, supported custom permalinks, static verification HTML, Jekyll-excluded paths, newly added pages, duplicate URLs, and page renames/removals.
- Use the same discovery implementation for sitemap/feed maintenance and the stylesheet-cache workflow, which currently maintains a second hardcoded page inventory.

**Execution and constraints:**

- Run automatically on pushes to `main` and pull requests targeting `main`.
- Use read-only repository permissions.
- Do not make network requests, install third-party dependencies, modify website files, submit URLs, or perform maintenance tasks.
- Keep the validator separate from sitemap/feed generation and other maintenance. It validates the generated/current sitemap; it does not write it.
- Report errors and warnings separately. Errors fail the workflow; warnings do not.
- Provide readable Actions logs and a GitHub Actions step summary.
- Use a short defensive workflow timeout (recommended: five minutes) for this deterministic local validator. This does not apply to manual audience research.

**Proposed blocking checks:**

| ID | Check |
| --- | --- |
| E01 | An automatically discovered published page has a missing or empty title. |
| E02 | A page contains multiple conflicting title declarations. |
| E03 | A canonical URL is malformed, duplicated/conflicting, or points to an unexpected URL for that page. |
| E04 | A published page explicitly prohibits indexing, such as with applicable `noindex` or `none` directives. |
| E05 | Sitemap XML is invalid. |
| E06 | The sitemap has missing, duplicate, or unexpected discovered published-page URLs. |
| E07 | Sitemap URLs conflict with the expected canonical URLs. |
| E08 | Applicable robots.txt rules explicitly disallow crawling of discovered published pages. |

**Proposed non-blocking warnings:**

| ID | Check |
| --- | --- |
| W01 | A meta description is missing or empty. |
| W02 | Page titles are duplicated across different pages. |
| W03 | Meta descriptions are duplicated across different pages. |
| W04 | A meta description is outside the 25–160 character range used in previous Bing Webmaster guidance. This is a diagnostic heuristic, not a universal search-engine limit. |
| W05 | A title is unusually long according to a documented heuristic, not a universal hard limit. |
| W06 | Open Graph sharing metadata is missing or incomplete. |
| W07 | Twitter/X Card sharing metadata is missing or incomplete. |
| W08 | A canonical declaration is missing. Malformed, duplicate, conflicting, or unexpected canonical URLs are blocking errors under E03. |
| W09 | Existing JSON-LD contains invalid JSON syntax. JSON-LD is not required on every page. |
| W10 | A page has no H1. Multiple H1 elements are not automatically treated as an SEO error. |
| W11 | An image lacks an alt attribute. An empty alt value remains valid for decorative images. |
| W12 | The document language declaration is missing or empty. |
| W13 | robots.txt is missing or does not declare the primary sitemap correctly. |

Missing Open Graph and Twitter/X metadata must remain warnings. They must not fail validation.

**Discovery and sitemap scope:**

- Validate the primary `sitemap.xml` against the automatically discovered page set.
- Validate the relevant `robots.txt` sitemap declaration and applicable crawl restrictions.
- Do not require JSON-LD, social metadata, or a particular number of H1 elements on every page.
- Do not initially validate `sitemap-index.xml`, `sitemap.txt`, `pages-map.xml`, or `llms.txt` as core technical requirements. Their roles and consumers differ; evaluate them separately through audience/discovery research or a later scoped decision.
- Do not reproduce sitemap last-modified generation in the validator. The existing sitemap-maintenance workflow remains responsible for generation and date maintenance.

**Verification plan:**

- Test automatic discovery with temporary fixtures, including newly added and nested pages, custom permalinks, excluded verification HTML, and page removals/renames.
- Confirm the current repository baseline and document existing warnings.
- Exercise missing and duplicate metadata, canonical errors, `noindex`, invalid sitemap/XML, missing and unexpected sitemap entries, invalid JSON-LD, and robots restrictions.
- Confirm missing social metadata and other warning-only findings do not fail the workflow.
- Confirm blocking errors do fail it.
- Confirm the validator makes no repository changes, performs no network requests, and the workflow has read-only permissions.
- Verify sitemap/feed generation and stylesheet-cache maintenance consume the shared discovered page set without hardcoded page inventories. Preserve page-specific last-modified behavior using page source history, shared dependencies, and explicitly declared page-specific dependencies where needed.
- Review the complete script and workflow diffs, then run the repository's required formatting and whitespace checks.

### 9.2 Manual audience-focused SEO research

**Purpose:** Help LiveStagix reach audiences whose needs and search intent match the actual product. Technical validation alone does not satisfy this goal.

**Execution:**

- Run only when explicitly requested.
- Do not schedule recurring research or trigger it automatically on pushes or pull requests.
- Do not impose an arbitrary execution-time limit.
- Research results are recommendations; no website content, metadata, or structure may be changed without explicit user approval.

**Research scope:**

- Identify relevant audiences, their needs, and the problems they are trying to solve.
- Research search intent, query wording, and relevant keyword opportunities.
- Examine public search results across multiple accessible search engines, rather than assuming all audiences use one engine.
- Use Google Search Console and Bing Webmaster Tools performance data when access and relevant data are available.
- Review relevant competing apps, websites, product listings, and their positioning.
- Identify content gaps and determine whether an existing page should be improved or a new page is justified.
- Produce prioritized recommendations for page targeting, titles, descriptions, headings, and content where supported by evidence.

**Evidence and product-fit requirements:**

- Keep Google-specific and Bing-specific performance metrics separate.
- Clearly label verified performance data, estimates, public search observations, and hypotheses. Do not present estimates as measured facts or combine engine-specific figures into a universal search-volume metric.
- Identify the sources and limitations supporting important recommendations.
- Prioritize audience relevance and search intent over raw search volume.
- Preserve LiveStagix's product positioning: it prepares and optimizes existing or built-in wallpaper content for the Android live-wallpaper experience. It does not create wallpapers from scratch and must not be positioned as a wallpaper maker or generator.
- When useful, compare new findings with previous research, but do not require a large historical database or a fixed retention system.

**Output:** A research report explaining the audience and intent targeted, evidence and sources, query opportunities, competitor observations, content gaps, affected or proposed pages, recommendation priority, and uncertainties or limitations.

**Implementation details still to be established:** The manual execution mechanism, available account/data access for Search Console and Bing Webmaster Tools, and any lightweight way to retain or compare reports. These must be investigated before choosing integrations or adding dependencies. No scheduled workflow is approved.

## 10. Planned work status

The SEO tooling described in section 9 is approved as a project direction, but implementation has not started. Keep it clearly separated from implemented functionality. Update this document after each capability is implemented and verified; do not mark a planned item implemented based only on a design or workflow file being drafted.
