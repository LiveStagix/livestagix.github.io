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
- Sitemap and Atom feed last-modified date updates derived from Git history.

See [STRUCTURE.md](STRUCTURE.md#8-automation) for the workflow file names and responsibilities. Always inspect the workflow source before changing automation.

## 7. Documentation and maintenance observations

The following are maintenance observations from the repository review, not claims about user-facing runtime failures:

- The current `AGENTS.md` previously contained an outdated four-page list; the authoritative published page set contains five pages.
- The current `llms.txt` lists four official website pages and omits the User Guide, although other repository resources include it. Its update should be handled as a separately scoped public-discovery change.
- `pages-map.xml` exists, but its consumer and maintenance process have not been established in this review. Do not remove or modify it without investigation.

## 8. Planned SEO tooling

**Status:** Approved in principle on 2026-12-12. Neither capability described below has been implemented. The details in this section are planned behavior, not current workflow functionality.

The SEO initiative has two complementary capabilities.

### 8.1 Technical SEO validator

**Purpose:** Detect technical SEO regressions in website source and discovery resources.

**Proposed files:**

- `scripts/seo_validator.py` — read-only validator using Python's standard library.
- `.github/workflows/seo-validation.yml` — dedicated GitHub Actions workflow.

**Execution and constraints:**

- Run automatically on pushes to `main` and pull requests targeting `main`.
- Use read-only repository permissions.
- Do not make network requests, install third-party dependencies, modify files, submit URLs, or perform maintenance tasks.
- Keep separate from the existing formatting, auto-formatting, sitemap/last-modified, stylesheet-cache, and IndexNow workflows.
- Report errors and warnings separately. Errors fail the workflow; warnings do not.
- Provide readable Actions logs and a GitHub Actions step summary.
- No arbitrary runtime limit is part of the approved design.

**Proposed blocking checks:**

| ID | Check |
| --- | --- |
| E01 | A required published page is missing. |
| E02 | A page title is missing or empty. |
| E03 | Page titles are duplicated. |
| E04 | A meta description is missing or empty. |
| E05 | Meta descriptions are duplicated. |
| E06 | A canonical URL is missing, malformed, incorrect, or duplicated. |
| E07 | A page explicitly prohibits indexing, such as with `noindex`. |
| E08 | Sitemap XML is invalid. |
| E09 | The sitemap has missing, duplicate, or unexpected published-page URLs. |
| E10 | Sitemap URLs do not match the expected canonical URLs. |
| E11 | JSON-LD contains invalid JSON syntax. |
| E12 | Sitemap-index XML is invalid or does not correctly reference the expected sitemap. |

**Proposed non-blocking warnings:**

| ID | Check |
| --- | --- |
| W01 | A meta description is outside the 25–160 character range used in the previous Bing Webmaster guidance. This is a diagnostic heuristic, not a universal ranking rule. |
| W02 | A title is unusually short or long according to a documented heuristic, not a universal hard limit. |
| W03 | Open Graph sharing metadata is missing or incomplete. |
| W04 | Twitter/X Card sharing metadata is missing or incomplete. |
| W05 | H1 usage or heading hierarchy appears missing, duplicated, or structurally suspicious. |
| W06 | A page has no JSON-LD structured data. This is an opportunity notice, not a requirement for every page. |
| W07 | A published page is omitted from `llms.txt`. |
| W08 | Sitemap `lastmod` is missing, malformed, or future-dated. |

Missing Open Graph and Twitter/X metadata must remain warnings. They must not fail validation.

**Proposed discovery-resource checks:**

| ID | Check |
| --- | --- |
| D01 | `robots.txt` is missing or has an incorrect sitemap declaration. |
| D02 | `sitemap.txt` has missing, duplicate, or unexpected published-page URLs. |
| D03 | `sitemap-index.xml` references a missing or unexpected sitemap. |
| D04 | `llms.txt` contains malformed or unexpected official website URLs. |

The role of `pages-map.xml` is not established. Do not make it a required validator input until its purpose and maintenance relationship have been investigated.

The exact page-inventory strategy and detailed parsing/normalization rules must be confirmed during implementation inspection. Do not assume a page-discovery rule that could accidentally include drafts, test files, or non-published HTML.

**Verification plan:**

- Test against temporary fixtures rather than changing live website pages to manufacture failures.
- Confirm the current repository baseline and document existing warnings.
- Exercise missing and duplicate metadata, canonical errors, `noindex`, invalid sitemap/XML, missing sitemap entries, invalid JSON-LD, and discovery-resource inconsistencies.
- Confirm missing social metadata and other warning-only findings do not fail the workflow.
- Confirm blocking errors do fail it.
- Confirm the validator makes no repository changes and the workflow has read-only permissions.
- Review the complete workflow and script diff, then run the repository's required formatting and whitespace checks.

### 8.2 Manual audience-focused SEO research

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

## 9. Planned work status

The SEO tooling described in section 8 is approved as a project direction, but implementation has not started. Keep it clearly separated from implemented functionality. Update this document after each capability is implemented and verified; do not mark a planned item implemented based only on a design or workflow file being drafted.
