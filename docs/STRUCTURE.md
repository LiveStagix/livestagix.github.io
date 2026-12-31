# Website Structure

This document describes the website as it is organized in the repository. It is an implementation reference, not a set of agent instructions.

## 1. Architecture overview

LiveStagix's public website is a lightweight static site published through GitHub Pages from the `main` branch. Its authored pages use HTML with Jekyll/Liquid front matter and includes, shared CSS, and vanilla JavaScript.

The repository does not contain a frontend framework, JavaScript bundler, or application build pipeline. GitHub Pages performs the Jekyll processing needed for the shared includes. The resulting public pages are static HTML; the browser does not fetch templates to assemble the page.

There is no repository-level `_config.yml` or `.nojekyll` file in the current source tree. GitHub Pages therefore uses its built-in Jekyll processing and default exclusions; do not assume custom Jekyll configuration exists.

## 2. Published pages

Each published page has its own directory entry point:

| Source | Public path | Responsibility |
| --- | --- | --- |
| `index.html` | `/` | Product landing page, feature overview, how-it-works content, FAQ, Google Play and direct APK routes, and latest-release presentation. |
| `user-guide/index.html` | `/user-guide/` | Detailed instructions for setup, media selection, photo motion, video enhancements, framing, Media Tuner, applying wallpapers, prepared media, local backup, settings, and troubleshooting. |
| `about/index.html` | `/about/` | Project background, development, app architecture, privacy approach, ownership, distribution, release verification, and support. |
| `privacy-policy/index.html` | `/privacy-policy/` | Published privacy policy for the app and website. |
| `security/index.html` | `/security/` | Package selection and release-verification information, including package metadata, SHA-256, signing-certificate checks, and VirusTotal report status. |

The page sources use shared header, footer, and Clarity includes. Page-specific content and page-specific behavior remain in their respective page files.

## 3. Shared includes

The `_includes/` directory contains:

- `header.html` — site identity, primary navigation, mobile navigation control, and the main call to action.
- `footer.html` — shared footer identity, navigation groups, distribution links, and project/trust links.
- `clarity.html` — Microsoft Clarity tracking snippet included by the pages.

These files are shared sources. A change to an include can affect multiple published pages.

## 4. Styles

- `styles.css` is the shared stylesheet for the site.
- It contains global tokens and base rules, shared navigation and footer styles, homepage sections, and page-specific layouts for the About, Privacy Policy, and Security pages.
- The shared header uses a wider capped container and switches to compact navigation through container queries when the available site-shell width is 1599px or less; full desktop navigation is reserved for wider containers.
- The homepage hero uses a wider text column than illustration column on wide desktop so its authored heading break fits at the 1440px review width; the separate layout at 1080px and below and mobile-specific rules remain in place.
- Responsive behavior and reduced-motion handling are part of the stylesheet's organization.
- Some page-specific presentation and interactive logic also exists inline in page HTML. Inspect the relevant page before assuming all presentation or behavior lives in the shared files.

The stylesheet cache workflow updates version query parameters on all five pages when `styles.css` changes. See [Automation](#8-automation).

## 5. Browser behavior

`script.js` contains shared browser-side behavior, including:

- Footer disclosure behavior that changes with the mobile breakpoint.
- The illustrative phone clock on the homepage.
- Latest release metadata loading and APK selection, including supported ABI choices and a universal fallback.
- Release-card details and checksum-copy interaction where the relevant elements exist.
- Responsive primary-navigation interactions and keyboard dismissal.
- The User Guide search field is an ARIA combobox controlling a listbox of matching guide topics; its expanded state follows the visibility of that result list.
- Smooth in-page navigation and reveal effects, with reduced-motion consideration.
- A custom overlay scrollbar with pointer and keyboard interaction.

Page-specific scripts remain in the page source where required. In particular, the Security page has inline logic for selecting release packages and presenting package-specific checksum, signing-certificate, and VirusTotal information. Do not assume the Security page's verification flow is implemented entirely by `script.js`.

## 6. Assets and release metadata

Important root-level assets and data files include:

- `public/` — public image and other static assets used by the site.
- `favicon.png` and `logo.svg` — site identity assets.
- `social-preview.png` — committed social-sharing image.
- `social-preview.svg` — source artwork for the social preview.
- `release.json` — release metadata consumed by the homepage's release presentation and download logic.
- `BingSiteAuth.xml`, `google41c4af822451fe97.html`, and the IndexNow key text file — search-engine verification or notification support files.

The website does not keep a duplicate APK distribution in this repository. Official APK assets are published in the separate `LiveStagix/LiveWP-Releases` repository. The website links to that release source and uses release metadata to present current package information.

## 7. Search and feed resources

The repository contains several public discovery resources:

- `robots.txt` — crawler access policy and sitemap location.
- `sitemap.xml` — canonical page URLs and page-specific last-modified dates.
- `sitemap-index.xml` — sitemap index referencing `sitemap.xml`.
- `sitemap.txt` — plain-text list of public page URLs.
- `feed.xml` — Atom feed containing the five public pages.
- `rss.xml` — RSS feed containing the public pages.
- `llms.txt` — orientation information for AI systems and other readers.

These resources are not interchangeable. Before changing or removing one, inspect its current contents, workflow references, and intended consumers. In particular, do not assume that a file is unused merely because a repository search does not find an internal reference.

## 8. Automation

The repository currently has six workflows under `.github/workflows`:

| Workflow | Observed responsibility |
| --- | --- |
| `check-source-format.yml` | Read-only formatting check for explicitly listed HTML/Liquid, CSS, and JavaScript files; checks whitespace and submits affected discovered page URLs to IndexNow only for pushes to `main`. It does not format or commit source files. Formatting allowlists remain explicit. |
| `auto-format-website.yml` | Manual-only formatter. It runs only when dispatched against `Development`, formats its explicit HTML/Liquid, CSS, and JavaScript allowlist, verifies the result, and commits changes only to `Development`. It cannot run its formatting job on `main`. |
| `verify-repository.yml` | Manual, read-only repository verification for Python syntax/tests, generated discovery-resource consistency, technical SEO validation, JSON/XML resources, formatting, JavaScript syntax, and tracked-source conflict markers. It never modifies or commits source files. |
| `sync-stylesheet-cache.yml` | Runs on `main` when `styles.css` or HTML sources change (or manually). It uses shared page discovery to find and update local shared-stylesheet and style-preload references. |
| `update-sitemap-lastmod.yml` | Runs automatically on every push to `main`; manual dispatch supports `main` or `Development`. It uses shared page discovery and dependency Git history to generate `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt`, committing only changed outputs to the selected branch. |
| `seo-validation.yml` | Runs on pushes to `main` and pull requests targeting `main`. It tests shared discovery, runs the read-only technical SEO validator, and fails on blocking errors while keeping warnings non-blocking. |
| `ui-audit.yml` | Builds the Jekyll site and runs the isolated Playwright Chromium UI audit on pushes to `Development` and `main`, pull requests targeting `main`, and manual dispatch. A `Development` push whose commit message contains `[capture-visual-baselines]` also captures mobile and desktop review screenshots. It does not deploy or modify website source. |

The sitemap, stylesheet-cache, and IndexNow URL-selection logic now share page records through `scripts/site_pages.py`. IndexNow uses `scripts/site_indexnow.py` to select pages whose source or validated dependencies changed. The formatting and auto-format workflows retain explicit file allowlists as safe-write boundaries. Workflow behavior can change independently of this document; inspect the source before relying on this summary for a proposed change.

## 9. Formatting configuration

- `.editorconfig` defines UTF-8, LF line endings, two-space indentation, and final newlines; Markdown trailing whitespace is preserved.
- `.prettierrc.json` defines the shared Prettier formatting options.
- `.prettierignore` excludes paths from formatting.
- The formatting workflows currently install pinned Prettier and the Shopify Liquid plugin versions. The workflow files are the source of truth for those versions and commands.

## 10. Publishing

GitHub Pages publishes the site from `main`. Jekyll processes the page front matter and shared includes. The repository's public site is `https://livestagix.devdas74.com/`.

The website source repository and the APK release repository have separate responsibilities. Do not treat the release repository as the website source repository or assume APK binaries belong in this repository.


## 11. Shared page-discovery maintenance

**Status:** Shared discovery, discovery-resource generation, and the technical SEO validator are implemented. Repository verification run [49060865753](https://github.com/LiveStagix/livestagix.github.io/actions/runs/49060865753) completed successfully with all 15 substantive steps passing and zero technical SEO errors or warnings. Its log included a Git default-branch initialization hint from a temporary-repository test; that test has been updated on `Development`, so the current candidate requires a fresh run. See [IMPLEMENTATION.md](IMPLEMENTATION.md#91-technical-seo-validator) for the verification boundary. The validator collects independent discovery errors, validates page metadata and crawler resources, and does not write website files. See [DECISIONS.md](DECISIONS.md#11-shared-page-discovery-implementation-design) for the design.

The maintenance layer uses one shared Python page-discovery module and reuses its page records in separate responsibilities:

- Sitemap/feed generation updates `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt`.
- Stylesheet-cache synchronization discovers local references to the shared `styles.css` without a hardcoded page list or expected reference counts.
- The technical SEO validator independently discovers pages, reports multiple independent discovery errors, and compares them with the primary sitemap. It remains read-only and does not run the generator.

For accurate page-specific last-modified dates, the shared module tracks each page's own source, recursively referenced Liquid includes, supported local HTML assets, and explicitly declared runtime dependencies. The homepage declares its `release.json` dependency through the generic `lastmod_dependencies` front-matter field.

The sitemap-maintenance workflow runs on every push to `main` so arbitrary declared dependency changes cannot be missed by a fixed path filter. The stylesheet-cache workflow runs for CSS and HTML source changes. These maintenance workflows remain separate.

The formatting and auto-format workflows retain their explicit file allowlists as safe-write boundaries. IndexNow URL selection is dependency-aware through the shared page records. Existing website page structure, Jekyll publishing configuration, sitemap index, and curated `llms.txt` remain unchanged. The failed experimental `pages-map.xml` was retired from Development after its purpose was confirmed.


## 12. IndexNow page selection

**Status:** Implemented on `Development`.

The source-format workflow continues to notify IndexNow only for pushes to `main`. Changed repository paths are passed to `scripts/site_indexnow.py`, which uses strict shared page discovery and each page's validated dependency set to select affected public URLs.

- A page source change selects that page.
- A shared include, stylesheet, script, or other detected local asset selects only pages whose dependency sets include it.
- Explicit front-matter dependencies such as `release.json` select the pages that declare them.
- New pages are included automatically through discovery; a deleted page has no current public URL to submit.
- Global publishing/layout changes and the existing key/workflow maintenance triggers retain an all-pages notification path.
- Discovery errors fail the IndexNow selection command; the workflow does not silently treat a failed selection as an empty URL list.
- The existing key-file verification, request payload, endpoint, and accepted HTTP status handling remain unchanged.

Unit tests cover page-specific changes, shared dependencies, explicit dependencies, unrelated/deleted paths, all-pages mode, invalid paths, and discovery failures. The workflow remains read-only with respect to repository contents.


## 13. Browser UI auditing

The browser UI auditor lives under `tests/ui/` and is separate from the website's runtime source.

- `package.json` pins Playwright Test and axe-core for repeatable browser and accessibility checks.
- `playwright.config.js` starts a local static server against the generated Jekyll output in `_site/` and records failure traces, screenshots, and video.
- `site.spec.js` checks the five published pages, including shared-header compact/wide desktop layout, element overlap, and CTA wrapping, shared navigation and footer, first-party page links, mobile/tablet/desktop horizontal overflow, navigation/footer/FAQ interactions, User Guide table-of-contents targets, homepage release selection, Security package metadata, browser exceptions and same-origin request failures, and WCAG 2.1 A/AA rules through axe-core.
- Release metadata and Security status responses are controlled test fixtures. This keeps those UI checks deterministic and avoids treating live release-service availability as a layout result.
- `.github/workflows/ui-audit.yml` builds the same Jekyll/Liquid output model used by GitHub Pages, installs Chromium, and runs the browser suite. Superseded runs are cancelled. Failure diagnostics are retained for seven days.
- External-service request failures and external console errors are attached as separate diagnostics rather than treated as first-party site failures. JavaScript exceptions, same-origin console errors, and failed same-origin requests fail the audit.

The initial auditor phase covers browser rendering, responsive behavior, core interactions, first-party browser diagnostics, and automated accessibility checks. Manual workflow dispatch can optionally capture full-page mobile and desktop screenshots for all five pages as a review artifact. A push to `Development` whose commit message contains `[capture-visual-baselines]` can request the same capture; ordinary pushes and pull requests do not capture screenshots. Before each full-page capture, the test scrolls through the page to activate viewport-triggered reveal content, waits for images and transitions, returns to the top, and checks that reveal elements are visible. The test has a dedicated 120-second timeout and asserts that all ten page/viewport screenshots were produced. The workflow summary reports whether capture was requested, why it was skipped on ordinary runs, the expected screenshot count, and whether the diagnostics artifact was uploaded. Standard audits and deliberate visual captures use separate concurrency groups, so a later ordinary push cannot cancel an active capture; newer runs supersede older runs only within their own category. The summary uses shell-safe plain text for its branch and marker instructions. This marker-based path is useful when GitHub does not expose manual dispatch because the workflow is not yet present on the default branch. These images are not accepted as baselines automatically; visual comparisons remain pending review and explicit baseline approval.


## 14. Custom-domain SEO configuration

**Current source configuration:** The public website origin is `https://livestagix.devdas74.com`. The shared origin constant in `scripts/site_pages.py` supplies generated page URLs and is also consumed by the SEO validator. All five published pages use matching canonical and Open Graph URLs. The shared header/footer, crawler resources, and curated `llms.txt` use the custom hostname.

The `CNAME` file contains `livestagix.devdas74.com`. GitHub Pages publishes from `main`; the production branch already had this CNAME before the custom-domain SEO correction. The Development copy keeps the candidate branch aligned for a future reviewed pull request.

The sitemap and feeds are generated resources. Use the existing `update-sitemap-lastmod.yml` workflow on `Development` after source changes; do not hand-edit generated `sitemap.xml`, `feed.xml`, `rss.xml`, or `sitemap.txt`.

This source configuration does not by itself prove that the public site currently serves the expected HTTP responses. Verify production endpoints after the approved changes are promoted and published.
