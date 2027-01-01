# Website Implementation Status

This document describes functionality observed in the repository source. It is a status reference, not a roadmap or a guarantee that external services are currently available.

## 1. Site foundation

**Implemented**

- Static website published through GitHub Pages from `main`.
- Five authored public pages: Home, User Guide, About, Privacy Policy, and Security & Integrity.
- Shared Jekyll/Liquid header and footer includes; no website analytics or session-recording script.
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
- Sections describing information handled by the app, local backup and diagnostics, third-party services, retention/deletion, permissions/security, and policy/contact information.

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

- Read-only source-formatting and whitespace validation.
- Manual, read-only repository verification, including Python syntax/tests, generated-resource consistency, and technical SEO validation.
- A separate manual auto-format workflow that writes only to `Development`.
- Dependency-aware IndexNow notifications from the source-format workflow for affected public pages on pushes to `main`.
- Stylesheet content-hash version synchronization.
- Sitemap, Atom, RSS, and plain-text feed maintenance from shared page discovery, with last-modified dates derived from Git history and page dependencies. Push-triggered maintenance runs on `main`; manual dispatch supports `main` or `Development` and commits generated outputs only to the selected branch. A read-only consistency mode checks the generated resources without writing them.

See [STRUCTURE.md](STRUCTURE.md#8-automation) for the workflow file names and responsibilities. Always inspect the workflow source before changing automation.

## 7. Documentation and maintenance observations

The following are maintenance observations from the repository review, not claims about user-facing runtime failures:

- Sitemap/feed maintenance, stylesheet-cache synchronization, and IndexNow URL selection now use shared page discovery and page dependency records rather than separate page inventories. The formatting workflows retain explicit file allowlists as safe-write boundaries.
- The source-format and auto-format workflows retain explicit file allowlists. IndexNow URL selection is implemented separately in `scripts/site_indexnow.py` and does not expand the formatter's write scope.
- `pages-map.xml` was an alternate sitemap filename created for an indexing test. The test failed, and the file was retired from `Development` on 2026-12-12. Repository inspection found no in-repository consumer or automated maintenance relationship.

## 8. Automatic page-discovery investigation

**Review date:** 2026-12-12

**Confirmed repository and publishing facts**

- The repository default branch is `main`, and GitHub Pages publishes the repository through its built-in Jekyll processing.
- The source tree contains no root `_config.yml` and no `.nojekyll` file.
- The five current content pages are `index.html`, `user-guide/index.html`, `about/index.html`, `privacy-policy/index.html`, and `security/index.html`. Each begins with a Jekyll front-matter block and currently uses `layout: null`.
- The root Google verification HTML file has no front matter. It is a static verification resource, not a content page.
- Jekyll processes files with valid front matter; files without front matter are copied as static files. GitHub Pages/Jekyll also applies default exclusions. See the Jekyll front-matter and GitHub Pages documentation.
- The current sitemap-maintenance workflow updates only `sitemap.xml` and `feed.xml`. `rss.xml` and `sitemap.txt` are static five-page lists. `sitemap-index.xml` is a stable pointer to the primary sitemap.
- The former `pages-map.xml` duplicated the five primary sitemap URLs with stale dates. Repository history identified it as an indexing-test artifact; the user confirmed the test failed, so it was retired from `Development` on 2026-12-12.


**Finalized discovery convention — approved 2026-12-12; implemented in the shared discovery module**

The exact rules are recorded in [DECISIONS.md](DECISIONS.md#10-automatic-published-page-discovery). The shared discovery implementation follows these rules:

- Discover only authored `.html` files with a Jekyll front-matter block beginning on the first line. Static HTML without front matter is not a content page for this inventory.
- Respect current Jekyll default exclusions: hidden/dot-prefixed and underscore-prefixed paths, plus `vendor` and `node_modules`. Do not invent broad exclusions for ordinary directories.
- Derive URLs from source paths: root `index.html` becomes `/`; nested `index.html` becomes its directory URL; other HTML files retain their `.html` path.
- Permit one simple static root-relative `permalink` scalar. Normalize a terminal `/index.html`. Reject URL origins, query/fragment components, traversal, Liquid expressions, duplicate declarations, and unsupported syntax.
- Detect normalized URL collisions and report them as discovery errors.
- Use `https://livestagix.devdas74.com` as a single shared site-origin constant.
- Discover independently from generated resources. Use the same page records for validation, sitemap/feed generation, and stylesheet-cache synchronization.
- Extract document title and meta description from page HTML; do not maintain per-page title/summary maps or fabricate missing metadata.
- For lastmod, include each page's own Git history and the histories of dependencies that affect it. Detect Liquid includes and local assets when reliable. Declare runtime/data dependencies such as `release.json` through generic per-page front matter, validate those paths, and avoid changing unrelated pages' dates.
- Limit the first implementation to HTML. Markdown page discovery requires a separately approved extension.
- Generate `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt`; retain `sitemap-index.xml` and curated `llms.txt`. The former `pages-map.xml` was left untouched during this initial implementation and was later retired after its failed indexing-test purpose was confirmed.
- Adapt the existing sitemap and stylesheet-cache workflows. Formatting/auto-format and IndexNow remain out of scope.

**Approved implementation design**

The exact implementation contract is recorded in [DECISIONS.md](DECISIONS.md#11-shared-page-discovery-implementation-design). The approved file and workflow changes are:

**Implemented shared-discovery and validator files**

- `scripts/site_pages.py` — shared discovery, URL resolution, metadata extraction, stylesheet-reference discovery, and validated dependency resolution. Includes URL-segment encoding and conflicting-description detection.
- `scripts/update_site_discovery.py` — generation and read-only consistency checking of `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt`.
- `scripts/seo_validator.py` — read-only technical SEO checks using shared discovery.
- `tests/test_site_pages.py` — discovery, metadata, permalink, include, asset, and dependency tests.
- `tests/test_site_discovery.py` — generated-resource and last-modified tests.
- `tests/test_seo_validator.py` — validator findings, severity, and read-only tests.
- `.github/workflows/seo-validation.yml` — read-only validator workflow.

**Adapted existing files**

- `.github/workflows/update-sitemap-lastmod.yml` — uses the generator and shared discovery; runs on every push to `main` because declared dependencies may be anywhere in the repository. Manual dispatch is allowed on `main` or `Development`; branch/event guards and the push target keep commits on the selected branch. It commits only changed generated outputs.
- `.github/workflows/sync-stylesheet-cache.yml` — uses shared discovery to find shared `styles.css` references, including preload links; the hardcoded page inventory and expected link counts have been removed; it runs when CSS or HTML sources change.

**Explicitly unchanged in this implementation**

- `.github/workflows/check-source-format.yml` and `.github/workflows/auto-format-website.yml`: retain explicit file lists as formatting/safe-write boundaries.
- IndexNow page selection is implemented separately in `scripts/site_indexnow.py`; its tests and source-format workflow integration are covered by the later dependency-aware IndexNow work in section 10.
- Existing page content, Jekyll publishing configuration, `sitemap-index.xml`, and curated `llms.txt`.
- No framework, build-system, or publishing-branch change. The previously preserved `pages-map.xml` was retired in a later, separately approved cleanup.

**Dependency convention**

The homepage declares `release.json` using the generic `lastmod_dependencies` YAML block list in its front matter. The shared module recursively resolves Liquid includes and supported local HTML assets, validates dependency paths, and uses Git history to calculate page-specific timestamps. Dynamic JavaScript behavior and other dependencies that cannot be inferred reliably must be declared explicitly. Unsupported or ambiguous declarations/references fail visibly rather than producing guessed dates.

**Tests and safeguards**

Use Python's standard library and `unittest` with temporary fixtures. Verify discovery and URL rules, recursive includes, dependency errors/cycles, local assets, per-page timestamps, stylesheet reference updates, all generated resources, validator errors versus warnings, and validator read-only behavior. Compare generated output with current repository files before enabling workflow commits.

**Status:** The shared discovery module, generator, tests, existing maintenance-workflow adaptations, and technical SEO validator are implemented on `Development`. Regression coverage includes encoded source paths, custom permalink escapes, conflicting meta descriptions, aggregated discovery errors, and validator severity behavior. The full read-only repository verification passed on 2026-12-12 in run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125): 67 tests passed and every substantive verification step succeeded.

## 9. SEO tooling

**Status:** The technical SEO validator, its unit tests, and its automatic read-only workflow are implemented on `Development` and have passed repository verification. Run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125) completed successfully with 67 tests passing. The validator reported zero blocking errors; eight social-metadata warnings remain non-blocking. Manual audience-focused SEO research remains planned and manual-only.

The SEO initiative has two complementary capabilities.

### 9.1 Technical SEO validator

**Purpose:** Detect technical SEO regressions in every automatically discovered published page and the site's primary discovery resources.

**Implemented files:**

- `scripts/seo_validator.py` — read-only validator using Python's standard library.
- `tests/test_seo_validator.py` — standard-library unit tests using temporary repository fixtures.
- `.github/workflows/seo-validation.yml` — dedicated GitHub Actions workflow.

**Implemented page-discovery behavior:**

- Follow the finalized page-source eligibility, URL-resolution, exclusion, metadata, and dependency rules in `docs/DECISIONS.md` section 10. Do not create a second discovery convention.
- Treat newly added eligible front-matter HTML pages as part of validation automatically; renames and removals must naturally update the discovered set.
- Discover from source independently, then compare the result with `sitemap.xml`; never use the sitemap as the only discovery source.
- Centralize discovery and test root pages, nested index pages, standalone HTML pages, supported custom permalinks, static verification HTML, Jekyll-excluded paths, duplicate URLs, invalid permalink declarations, and aggregated independent discovery failures. New pages, renames, and removals are reflected by source-based discovery.
- Use the same discovery implementation for sitemap/feed maintenance and the stylesheet-cache workflow.

**Workflow and execution constraints:**

- Run automatically on pushes to `main` and pull requests targeting `main`.
- Use read-only repository permissions.
- Do not make network requests, install third-party dependencies, modify website files, submit URLs, or perform maintenance tasks.
- Keep the validator separate from sitemap/feed generation and other maintenance. It validates the generated/current sitemap; it does not write it.
- Report errors and warnings separately. Errors fail the workflow; warnings do not.
- Provide readable Actions logs and a GitHub Actions step summary.
- The dedicated SEO workflow and manual repository-verification workflow use ten-minute job timeouts. This does not apply to manual audience research.

**Blocking checks implemented:**

| ID | Check |
| --- | --- |
| E00 | Page discovery or source inspection failed; all independent discovery errors are collected and reported. |
| E01 | An automatically discovered published page has a missing or empty title. |
| E02 | A page contains multiple conflicting title declarations. |
| E03 | A canonical URL is malformed, duplicated/conflicting, or points to an unexpected URL for that page. |
| E04 | A published page explicitly prohibits indexing, such as with applicable `noindex` or `none` directives. |
| E05 | Sitemap XML is invalid. |
| E06 | The sitemap has missing, duplicate, or unexpected discovered published-page URLs. |
| E07 | Sitemap URLs must use HTTPS and the expected site origin. |
| E08 | Applicable robots.txt rules explicitly disallow crawling of discovered published pages. |

**Non-blocking warnings implemented:**

| ID | Check |
| --- | --- |
| W01 | A meta description is missing or empty. |
| W02 | Page titles are duplicated across different pages. |
| W03 | Meta descriptions are duplicated across different pages. |
| W04 | A meta description is outside the 25–160 character range used in previous Bing Webmaster guidance. This is a diagnostic heuristic, not a universal search-engine limit. |
| W05 | A title exceeds the 60-character diagnostic heuristic; this is not a universal hard limit. |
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
- Do not validate `sitemap-index.xml`, `sitemap.txt`, or `llms.txt` as core technical requirements. Their roles differ; evaluate them separately through audience/discovery research or a later scoped decision.
- Do not reproduce sitemap last-modified generation in the validator. The existing sitemap-maintenance workflow remains responsible for generation and date maintenance.
- The generator rejects missing or conflicting page titles before calculating dependency dates or building feed resources. Missing descriptions remain empty in generated feed entries; no fallback copy is invented.

**Verification record:** The repository verification run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125) completed successfully on `Development`. Its successful steps covered Python syntax, unit and Git integration tests, generated discovery-resource consistency, technical SEO validation, JSON/XML validation, HTML/Liquid and CSS/JavaScript formatting, JavaScript syntax, and tracked-source conflict-marker checks. The test suite reported 67 passing tests. The technical SEO validator completed with zero blocking errors and eight non-blocking social-metadata warnings: incomplete Open Graph and Twitter/X metadata on the About, Privacy Policy, Security, and User Guide pages. Those page metadata gaps were subsequently corrected on Development; a fresh run is pending.

This run verifies the repository checks above; it does not establish that IndexNow accepted a live submission or that the `Development` branch was deployed to production.

### 9.1.1 Zero-warning verification follow-up

**Requirement:** Repository verification must finish with **zero warnings**, not merely zero blocking errors. Warnings and warning-like tool output must be fixed at their source; do not hide, filter, downgrade, or suppress them.

**Latest completed repository-wide verification:** Run [49060865753](https://github.com/LiveStagix/livestagix.github.io/actions/runs/49060865753) completed successfully on `Development`, commit `d98cecbc866047824cfecac5334e0444f4bdf7dc`. All 15 substantive verification steps passed, including Python syntax and tests, generated discovery-resource consistency, technical SEO, JSON/XML validation, formatting, JavaScript syntax, and tracked-source conflict-marker checks. Technical SEO reported zero errors and zero warnings.

**Log review:** The run contained no GitHub Actions warning annotations and no Node.js or Actions runtime/deprecation warnings. It did contain Git's default-branch initialization hint because a Git integration test invoked `git init` without selecting an initial branch name. That hint is not a workflow annotation, but it violates the repository's zero-warning log standard. The test was corrected on `Development` in commit `753b1609baf615897b35994d50544db30916fa18` to initialize its temporary repository with an explicit `main` branch.

**Verification boundary:** Run `49060865753` verifies only commit `d98cecbc866047824cfecac5334e0444f4bdf7dc`. It predates the approved correction to the Git integration test and the documentation updates in this deployment-preparation task. Run repository verification again after those changes and review the complete logs, including post-job cleanup, before treating the candidate as ready for promotion.

**Implemented fixes:** The four affected pages have complete Open Graph and Twitter/X Card metadata, using the existing `social-preview.png` while preserving page-specific titles, descriptions, and canonical URLs. All six workflows use the current `v7` releases of the applicable checkout, Node.js setup, and Python setup actions. No warning suppression or validator relaxation was introduced.

**Change boundary:** The current fixes and approved page-copy updates are on `Development`. No change to `main` has been made.

### 9.2 Manual audience-focused SEO research

**Purpose:** Help LiveStagix reach audiences whose needs and search intent match the actual product. Technical validation alone does not satisfy this goal.

**Execution:**

- Run only when explicitly requested.
- Do not schedule recurring research or trigger it automatically on pushes or pull requests.
- Do not impose an arbitrary execution-time limit.
- Research results are recommendations; no website content, metadata, or structure may be changed without explicit user approval.

**Research scope:**

- Identify relevant audiences, their needs, and the problems they are trying to solve.
- Use an engine-agnostic core methodology for audience research, search intent, query wording, keyword opportunities, competitor positioning, content gaps, and technical discoverability. Do not make the methodology dependent on one search provider.
- **Traditional search:** Examine public results across multiple accessible web search engines when relevant. Google Search Console and Bing Webmaster Tools are the selected primary first-party performance sources for the current operating scope, subject to user-authorized access. Other webmaster platforms are not part of the default setup; consider them only when a specific market or research question justifies the added effort. Other providers may be added when useful data and access are available.
- **AI-powered search and answer engines:** Include these discovery surfaces from the beginning as a distinct research category. Examine relevant brand/product mentions, citations or linked sources, answer visibility, and the kinds of queries for which LiveStagix is surfaced, where these observations can be gathered reliably. Do not assume that conventional ranking, impression, click, or search-volume metrics exist or are comparable for these surfaces.
- Review relevant competing apps, websites, product listings, and their positioning.
- Identify content gaps and determine whether an existing page should be improved or a new page is justified.
- Produce prioritized recommendations for page targeting, titles, descriptions, headings, and content where supported by evidence.

**Evidence and product-fit requirements:**

- Keep performance metrics separated by their originating search engine, provider, and reporting definition. Do not combine them into a universal search-performance or search-volume figure.
- Keep AI-search/answer-surface observations separate from conventional web-search performance metrics. Identify the platform and observation method; do not describe an observed mention or citation as a measured ranking unless the source actually provides that metric.
- Clearly label verified performance data, estimates, public search observations, sampled AI-generated answers, and hypotheses. Do not present estimates or limited samples as measured facts.
- Identify the sources, collection date where relevant, sampling limits, and other limitations supporting important recommendations.
- Prioritize audience relevance and search intent over raw search volume.
- Preserve LiveStagix's product positioning: it prepares and optimizes existing or built-in wallpaper content for the Android live-wallpaper experience. It does not create wallpapers from scratch and must not be positioned as a wallpaper maker or generator.
- When useful, compare new findings with previous research, but do not require a large historical database or a fixed retention system.

**Output:** A research report explaining the audience and intent targeted, discovery surfaces examined, evidence and sources, query opportunities, competitor observations, content gaps, affected or proposed pages, recommendation priority, and uncertainties or limitations. Report traditional search metrics and AI-search observations in distinct sections.

### Provider-independent operating model

**Architecture status:** Defined in [DECISIONS.md](DECISIONS.md#14-provider-independent-audience-focused-seo-research-architecture). The research framework is provider-independent; integrations and tools are optional evidence sources.

### Selected free webmaster platforms: Google and Bing

**Decision status:** Approved on 2026-12-13. Google Search Console and Bing Webmaster Tools are the two primary first-party search-performance sources. This is a deliberately small operating scope; it does not claim that these engines represent every country or search engine.

| Platform | How LiveStagix will use it |
| --- | --- |
| Google Search Console | Review Google Search queries and landing pages, clicks, impressions, click-through rate, average position, search appearance, and relevant indexing reports. Use query/page filters and date comparisons to find audience and content opportunities. |
| Bing Webmaster Tools | Review Bing search queries and pages, clicks, impressions, click-through rate, average position, crawl/indexing diagnostics, and its keyword research where useful. Review AI Performance citations separately when that report is available. |

**Operating procedure**

1. The LiveStagix properties are already ownership-verified in Google Search Console and Bing Webmaster Tools. The user accesses each platform directly; this documentation does not connect accounts or grant permissions.
2. For a research request, select a clear question, target market/language, relevant date range, and pages or query themes to examine.
3. Review the corresponding report in GSC and Bing WMT. Record the property, date range, filters, report, collection date, and relevant metric definitions.
4. Identify relevant queries and landing pages. Look for existing impressions/clicks, weak click-through opportunities, and pages that may not satisfy the observed intent. Treat missing rows or limited report data cautiously.
5. Use Bing keyword research as an additional clue when relevant. Use public search results and other free sources to investigate questions not answered by either webmaster platform.
6. Examine Bing AI Performance only as a separate AI-citation observation. Do not combine those observations with conventional search rankings, clicks, or impressions.
7. Report Google and Bing findings separately, then make a shared recommendation only where the evidence supports it. Include confidence, coverage gaps, and limitations.
8. Propose page/content changes; do not edit the website until the user separately approves the specific change.

**Rules and limitations**

- Both selected platforms are free for this intended use. Account registration, site verification, report availability, API quotas, and market-specific coverage may impose practical limits.
- Never add Google and Bing metrics together or describe one platform's data as global search performance.
- Public research may examine other engines when a particular audience or market makes that useful, but do not add country-specific webmaster platforms by default. Baidu is excluded from the selected setup.
- No paid SEO suite, subscription, paid API usage, scheduled rank tracking, additional GitHub Actions workflow, or website tracking change is required.
- Keep account credentials, private property data, and raw exports out of the public repository. Research remains manually requested and produces recommendations only.

**Research categories**

1. **Traditional search discovery:** Public result and query research across multiple accessible search engines. Record the engines and markets actually examined; do not infer universal coverage from one engine.
2. **First-party performance data:** Search and website metrics from webmaster or analytics properties when the user has authorized access. Keep each provider's metrics and reporting definitions separate.
3. **AI-powered search and answers:** Sampled observations from relevant AI search/answer platforms, reported separately from conventional search metrics.
4. **External research:** Audience needs, intent, keyword opportunities, competitors, backlinks, market context, and content gaps.

**Provider evaluation**

Before selecting or connecting a provider, document the research need it serves, supported engines/platforms, geographic and language coverage, data freshness, collection method, API/export/interface options, permissions, usage limits, cost, and known limitations. Prefer first-party sources for the performance data they own. Third-party SEO platforms may supplement research but must not become mandatory dependencies or replace source-specific metrics with estimates presented as measured facts.

OpenSEO is one optional candidate, not the framework or a prerequisite. No provider connection, project creation, subscription, paid query, or tracking setup is implied by this plan.

**Evidence record**

For each important finding, preserve the source/provider, research category and platform, original metric or observation, source definition, collection method and date, relevant market and language, device/interface context, query or prompt, sample size or coverage, confidence, and limitations. Label first-party measured data, third-party estimates, public search observations, sampled AI responses, and hypotheses distinctly. Retain original units and definitions; do not combine unlike metrics into a universal score.

**AI visibility procedure**

- Build a repeatable set of prompts from relevant audience needs and product use cases. Separate stable comparison prompts from exploratory prompts.
- Run selected prompts manually across the chosen AI platforms and markets.
- Record platform and model/version when available, prompt, language, market, interface/collection method, date, response availability, LiveStagix mentions, website citations/links, answer context, and relevant competitors.
- Treat results as sampled observations affected by model changes, personalization, account state, market, and time. A failed or unavailable check is not evidence of absence.
- Report sample size and limitations. Do not claim universal visibility, ranking, or search volume from prompt samples.

**Coverage and reporting**

Each report should state its objective, audience, intended markets/languages, scope, platforms examined, unavailable sources, collection period, evidence methods, and limitations. Present traditional search performance by provider and property, AI visibility in its own section, and external audience/competitor findings separately. Recommendations should identify supporting evidence, confidence, affected existing pages or justified new-page opportunities, and priority. Prioritize product relevance and search intent over raw volume.

Global research must be market-aware. Record country, language, and relevant device/interface context; disclose unavailable markets and engines rather than implying comprehensive global coverage.

**Execution and safeguards**

- Research remains explicitly user-initiated and manual-only. No schedule, recurring tracking, push-triggered research, or pull-request-triggered research is approved.
- ChatGPT is the manual coordination and reporting interface, not a provider lock-in requirement. Direct provider interfaces, exports, APIs, and optional connected tools may be used according to the task and authorization.
- The existing technical SEO validator remains separate and read-only.
- Reports produce recommendations only. Website edits, metadata changes, source changes, and workflow changes require separate explicit approval.
- Do not store credentials, private account data, or detailed performance exports in the public website repository by default. Use a user-controlled/private report location when retention is requested.
- Disclose expected charges and free alternatives before any paid activity. Do not incur costs or enable provider-side tracking without explicit approval.
- Do not impose an arbitrary research time limit; report partial coverage and access failures honestly.

**Current status and remaining work**

The provider-independent research architecture and evidence/report requirements are finalized in [DECISIONS.md](DECISIONS.md#14-provider-independent-audience-focused-seo-research-architecture). Google Search Console and Bing Webmaster Tools are the selected primary first-party webmaster sources in [DECISIONS.md](DECISIONS.md#15-google-and-bing-as-the-primary-webmaster-data-sources). Both website properties have been ownership-verified.

The confirmed operating setup is:

- **Google Search Console:** Ownership is verified. Google has not successfully fetched the submitted sitemap; the user has been submitting individual URLs for indexing manually. This is a known external-platform issue and is not part of this documentation task.
- **Bing Webmaster Tools:** Ownership is verified, the sitemap has been fetched, and IndexNow is implemented in the repository.
- **Website analytics:** No visitor-behaviour analytics, session recording, or heatmap service is currently installed. Microsoft Clarity was removed from the production website on December 31, 2026.

The remaining audience-research work is operational rather than architectural:

1. Establish a concise repeatable manual research procedure and report template.
2. Review available GSC and Bing performance data separately, preserving each platform's definitions and coverage.
3. Conduct public search, audience-intent, keyword, competitor, and content-gap research for a defined market and objective.
4. Define a practical, free/manual sampling procedure for relevant AI-powered search and answer surfaces.
5. Compare findings across research runs when useful, without requiring a permanent database or public-repository archive.

No new GitHub Actions workflow, repository-side research runner, scheduled research, or paid service is part of this research architecture. Website behavioral tracking remains disabled by the separate site privacy decision. Detailed research outputs should remain outside the public repository by default.

## 10. Current SEO work status

Shared page discovery, discovery-resource generation, and the technical SEO validator are implemented. Run [49060865753](https://github.com/LiveStagix/livestagix.github.io/actions/runs/49060865753) passed all 15 substantive steps on Development commit `d98cecbc866047824cfecac5334e0444f4bdf7dc`, with zero technical SEO errors or warnings. Its log included a Git default-branch initialization hint from a temporary-repository test; the test correction is now on `Development`; verification must be repeated after the correction and documentation updates. Manual audience-focused SEO research remains deferred until after deployment and manual-only. Per the deployment-first scope decision in [DECISIONS.md](DECISIONS.md#16-deployment-before-further-website-expansion), additional page/content projects are deferred until after deployment.


## 11. Dependency-aware IndexNow notifications

**Status:** Implemented and verified on `Development`. The repository verification run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125) passed the 67-test suite and the source-formatting checks. The IndexNow selector tests are included in that suite. This verifies selector logic and workflow source checks, not a live IndexNow endpoint submission.

**Files**
- `scripts/site_indexnow.py` — maps changed repository paths to affected discovered page URLs using each page's validated dependency set.
- `tests/test_site_indexnow.py` — standard-library tests for page-specific, shared, explicit, unrelated, and invalid changes.
- `.github/workflows/check-source-format.yml` — invokes the selector only for pushes to `main`; preserves the existing IndexNow key verification and HTTP submission flow.

**Behavior**
- Page-source changes select their own discovered URL.
- Changes to shared local assets select only pages whose dependency sets include those assets.
- Explicit front-matter dependencies, including the homepage's `release.json`, are handled without page-specific mappings.
- New pages participate automatically through shared discovery.
- Deleted pages have no current URL to submit. Renamed pages are represented by the new path in the Git diff and select the newly discovered page URL.
- Existing global triggers for layout/configuration and notification infrastructure retain all-pages selection.
- A strict discovery failure stops URL selection and fails the workflow instead of being swallowed by process substitution.
- Notifications remain limited to pushes on `main`; the workflow's formatter allowlists and repository write permissions are unchanged.

**Verification boundary:** Automated tests and repository source-format checks passed in run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125). The run does not prove that a real IndexNow request was accepted by the external endpoint.


## 12. Browser UI auditor

**Status:** Initial browser suite implemented and executed on `Development`. Run [51833157185](https://github.com/LiveStagix/livestagix.github.io/actions/runs/51833157185) completed the build and browser checks; 31 checks passed and the accessibility assertion failed on one existing User Guide issue.

**Implementation**
- `tests/ui/package.json` pins Playwright Test and axe-core without adding dependencies to the website runtime.
- `tests/ui/playwright.config.js` runs Chromium against a local server serving the generated Jekyll output.
- `tests/ui/site.spec.js` covers all five published pages, shared structure, first-party page links, three viewport widths, navigation/footer/FAQ behavior, User Guide table-of-contents targets, homepage release selection and checksum, Security package metadata, first-party browser diagnostics, separately attached external-service diagnostics, and axe WCAG 2.1 A/AA rules.
- Test fixtures provide deterministic release metadata and Security scan-status responses. Live external release services are not used as test oracles.
- `.github/workflows/ui-audit.yml` builds the site with the GitHub Pages Jekyll build action, installs pinned Node dependencies and Chromium, and runs the suite. It triggers on `Development` and `main` pushes, pull requests to `main`, and manual dispatch. It cancels superseded runs and retains failure diagnostics for seven days.

**Change boundary:** Only auditor tooling, workflow configuration, and documentation are changed. No website HTML, CSS, shared JavaScript, page-specific scripts, or publishing configuration is modified. The workflow does not deploy.

**Observed first audit:** All five page smoke checks, all 15 responsive viewport checks, navigation/footer behavior, homepage release selection/checksum, Security package metadata, first-party page-link checks, FAQ behavior, and User Guide table-of-contents checks passed (31 checks total). The axe scan found one critical `aria-allowed-attr` violation on `#guide-search-input` on the User Guide. The input currently exposes `aria-expanded`, which axe reports as unsupported for its present role. This is a website-source finding, not an auditor setup failure. No website UI source was changed; the correction requires a separate approved UI change.

**Workflow cleanliness:** The audit runner is pinned to Ubuntu 24.04 because Playwright 1.56.1 cannot install Chromium dependencies on the runner's Ubuntu 26.04 image. The artifact uploader is pinned to `actions/upload-artifact@v6` to use Node 24; the verified run had no Actions warning annotations or Node 20 deprecation warning.

**Verification boundary:** The run covers the configured Chromium version, viewport sizes, controlled fixture data, and assertions. It does not establish cross-browser/device correctness or live external-service health. The audit is expected to remain red while the confirmed accessibility issue exists; the rule is not excluded or downgraded.

**Shared-header layout correction:** Review of the Security-page failure screenshot from run [51833541386](https://github.com/LiveStagix/livestagix.github.io/actions/runs/51833541386) and the subsequent 1440px failures in run [51834469560](https://github.com/LiveStagix/livestagix.github.io/actions/runs/51834469560) established that the header's 1290px maximum width constrained the full navigation even on a wide viewport. The header now has a 1540px maximum width and uses intrinsic brand/CTA grid tracks with a flexible navigation track. Both shared-header container queries switch to compact navigation through 1599px; full navigation is enabled from 1600px. The CTA remains on one line. Twenty browser regression cases cover all five pages at 1280px, 1440px, 1559px, and 1600px, checking the expected navigation mode and overlap between visible header elements. The workflow result is pending; these changes are not yet described as verified.

**User Guide search accessibility correction:** The search field exposes an expanded state and controls a listbox popup. Its input now has role=combobox, matching the existing aria-autocomplete, aria-controls, and dynamically updated aria-expanded attributes. The axe rule remains enabled; the next browser audit must verify the violation is resolved without breaking search behavior.

**Visual baseline review:** Manual dispatch supports `capture_visual_baselines`. Pushes to `Development` also capture screenshots when the commit message contains `[capture-visual-baselines]`; this permits a deliberate capture without relying on manual dispatch being available from the repository's default branch. The capture covers full-page mobile (390×844) and desktop (1440×900) screenshots for all five pages. The capture test has a dedicated 120-second timeout so its scroll, settling, and screenshot work does not inherit the default 30-second test limit. It asserts that all ten page/viewport screenshots were produced. Before each full-page capture, it scrolls through the page to activate viewport-triggered reveal content, waits for images and transitions to settle, returns to the top, and checks that reveal elements are visible. Ordinary pushes, pull requests, and manual runs with the input disabled skip this capture. The workflow's final Actions summary explicitly states whether capture was requested, why the screenshot test was skipped on an ordinary run, the expected screenshot count, and whether the diagnostics artifact was uploaded. A successful audit with capture requested confirms the capture test passed; the uploaded artifact contains the screenshots for review. The marker is recognized only on pushes to Development; manual workflow dispatch uses its capture_visual_baselines boolean input. Concurrency groups are separated into standard audits and deliberate visual captures, so a later ordinary push cannot cancel an active capture. Newer runs still supersede older runs within the same category. The summary uses shell-safe plain text for branch and marker instructions. The screenshots are review material, not approved baselines.

**Not yet implemented:** Image-diff comparison against committed visual baselines. This is deliberately held until the initial screenshots have been reviewed and the baseline set is explicitly approved. Baselines will not be auto-updated.

**Homepage desktop hero heading refinement:** The authored heading retains its explicit two-line break and current responsive font sizing. The wide-desktop hero grid allocates more width to the text column (`1.08fr`) and slightly reduces the illustration column (`0.92fr`, 400px minimum) so “Your screen,” can remain on one line at the 1440px review viewport. The separate layout at 1080px and below and the mobile-specific heading rules remain unchanged. A marked CSS commit triggers full-page screenshots for visual verification.


## 10. Custom-domain SEO alignment

**Implemented on Development; production promotion pending**

The LiveStagix website's configured public origin is `https://livestagix.devdas74.com`. The shared `PUBLIC_ORIGIN` constant in `scripts/site_pages.py` is the single source used by page discovery, sitemap/feed generation, and the technical SEO validator.

The Development candidate aligns:
- Canonical and Open Graph URL metadata, including the homepage's structured-data URLs, across all five published pages.
- Absolute internal navigation links in the shared header and footer.
- `robots.txt`, `sitemap-index.xml`, the curated `llms.txt`, and the repository's public website links.
- SEO validator and shared page-discovery test fixtures.
- The `CNAME` file with the already-configured custom hostname.

The existing sitemap/feed generator remains responsible for `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt`; these generated resources must be refreshed on Development after the origin change. The production `main` branch and GitHub Pages publishing settings are not changed by this Development implementation. Production promotion requires a reviewed pull request.

**Verification boundary:** Repository tests and generated-resource checks can verify source consistency, not public DNS, TLS, redirects, crawler access, or Google Search Console processing. Those require live endpoint checks after production publication.


## 11. Production privacy reconciliation on Development

**Implemented and browser-audited on Development; production remains unchanged.**

On 2027-01-01, pull request [#6](https://github.com/LiveStagix/livestagix.github.io/pull/6) merged the 13 production-only commits from `main` into `Development`. The merge preserved the three Development-only commits and their custom-domain/social-preview work. The merge commit is `75dcffcfab36c5cd03e854ce3db0c6ea9e8cb907`; `main` remains at `5b5b9b570acecdc1bacbc0c826131ac92bac4803`.

The reconciled Development source now:
- Removes the Microsoft Clarity include from all five published pages and deletes `_includes/clarity.html`.
- Removes the deleted include from the source-format, auto-format, and repository-verification workflow allowlists.
- Carries the updated Privacy Policy and the no-behavioral-analytics decision into the implementation and structure documentation.
- Preserves the existing custom-domain metadata and the Development social-preview image reference at `https://livestagix.devdas74.com/social-preview.png`.
- Includes the production Atom and RSS feed updates.

**Source inspection:** All five published pages were checked for Clarity runtime URLs/scripts and references to the deleted include; none remain. The remaining Clarity mentions in documentation describe the historical removal decision. The deleted include returns HTTP 404 from the Development repository contents API. The Privacy Policy explicitly states that the website does not currently use a dedicated visitor analytics, session-recording, or heatmap service.

**Browser verification:** GitHub Actions run [53067177837](https://github.com/LiveStagix/livestagix.github.io/actions/runs/53067177837) completed successfully on the merge commit. The Jekyll build and Chromium UI audit passed: 53 tests passed, zero failed, and one screenshot-capture test was intentionally skipped because this was a standard run without the visual-capture marker. All five page accessibility scans passed their configured WCAG 2.1 A/AA axe checks.

**Remaining verification:** This standard UI run did not capture the ten visual-review screenshots. A separate marked Development documentation commit requests that capture. The read-only repository verification and source-format workflows are manual-only or otherwise not triggered by a Development push; they still require their own run before production promotion. No production merge or deployment is authorized by this reconciliation.
