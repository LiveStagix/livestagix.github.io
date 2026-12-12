# Website Decisions

This document records current repository conventions and constraints that contributors should preserve. It distinguishes directly observable implementation choices from historical rationale that has not been established. It is not a substitute for reviewing the current source.

## 1. Static, dependency-light website

**Current decision:** Keep the public website as a lightweight static GitHub Pages site using HTML, CSS, vanilla JavaScript, and the existing Jekyll/Liquid include mechanism.

**Evidence:** The published page sources, shared includes, `styles.css`, and `script.js` implement the site. The repository has no frontend framework or bundler configuration.

**Constraint:** Do not introduce a frontend framework, bundler, build system, or runtime dependency without explicit approval.

**Rationale status:** The current architecture is clear from the source. A more specific historical explanation for why this architecture was originally selected is not recorded here.

## 2. Main is the publishing branch

**Current decision:** GitHub Pages publishes from `main`.

**Evidence:** Repository publishing configuration and existing repository instructions identify `main` as the publishing branch.

**Constraint:** Website changes intended for publication must respect the existing `main` publishing arrangement. Do not change Pages settings or introduce another deployment branch without explicit approval.

## 3. Shared site elements have one source

**Current decision:** Shared navigation, footer, and Clarity code are maintained through the Jekyll includes in `_includes/`.

**Evidence:** The five page sources include the shared header, footer, and Clarity snippets.

**Constraint:** When changing a shared include, inspect all affected pages and verify the result across page contexts. Avoid copying shared markup into individual pages without a clear, approved reason.

## 4. Shared styling and browser behavior remain centralized

**Current decision:** `styles.css` and `script.js` provide shared styling and browser behavior, while page-specific code can remain in page sources where the current implementation requires it.

**Evidence:** The shared files contain global styles and common browser behavior. The Security page also contains its own release-verification logic.

**Constraint:** Preserve this division unless an approved task requires a scoped change. Do not move page-specific logic or introduce abstractions solely for stylistic consistency.

## 5. Release distribution is separate from website source

**Current decision:** The website presents official distribution routes, while APK assets are published in `LiveStagix/LiveWP-Releases`. The website consumes release metadata rather than storing duplicate APK files.

**Evidence:** `release.json`, homepage release logic, website links, and the repository README identify the separate release repository as the APK distribution source.

**Constraint:** Preserve the separation. Do not add APK binaries to the website repository or change release naming/metadata conventions without checking the release workflow and obtaining approval.

## 6. Search discovery resources are maintained as distinct outputs

**Current decision:** Sitemap, crawler, feed, verification, and AI-orientation files are maintained as separate public resources.

**Evidence:** The repository contains `robots.txt`, multiple sitemap formats, Atom and RSS feeds, verification files, and `llms.txt`. Automation updates selected resources.

**Constraint:** Do not delete, merge, or repurpose these files based only on a lack of internal references. Check their public role and automation dependencies first.

**Open point:** The intended consumer and maintenance process for `pages-map.xml` have not been confirmed in this review.

## 7. Readability and accessibility are requirements

**Current decision:** Authored source is kept readable and formatted with the repository's Prettier configuration. The site preserves semantic markup, keyboard behavior, responsive layouts, and reduced-motion considerations.

**Evidence:** The repository formatting configuration and workflows, semantic page markup, and shared interaction code.

**Constraint:** Do not minify or code-golf authored source. Do not remove accessibility or responsive behavior as incidental cleanup.

## 8. Historical rationale and future changes

This file records the current constraints supported by repository evidence. It does not invent the original author's reasoning where that reasoning is not documented.

When a material new decision is approved, add an entry containing:

- The decision and its date.
- The problem or requirement it addresses.
- The alternatives considered, when relevant.
- The reason for the selected approach.
- The affected files or systems.
- Any trade-offs, constraints, or follow-up work.

If a decision is replaced, mark the old entry as superseded and link to the replacement. Do not silently rewrite history.

## 9. SEO tooling: separate technical validation from audience research

**Decision date:** 2026-12-12

**Decision:** Develop the SEO initiative as two complementary capabilities with different execution models:

1. A technical SEO validator that runs automatically on pushes to `main` and pull requests targeting `main`.
2. An audience-focused SEO research capability that runs only when manually requested. It must not run on a schedule.

**Problem addressed:** Technical correctness alone does not help the website consistently reach the people whose needs match LiveStagix. The project needs both reliable technical checks and evidence-based audience/search opportunity recommendations.

### Technical validator and automatic discovery constraints

- Keep validation read-only: it must not modify website files, submit URLs, or change repository state.
- Prefer Python's standard library; do not add third-party dependencies without a demonstrated need and approval.
- Do not make network requests from the validator.
- Discover published HTML pages automatically from repository page-source conventions. Do not maintain a hardcoded list of published page paths.
- Discovery must distinguish publishable page sources from Jekyll internals, shared includes, assets, search-engine verification files, drafts, and other non-page HTML. Derive public URLs from source paths and applicable Jekyll front matter/permalink rules.
- Use the automatically discovered page set as the basis for page validation and sitemap consistency checks. The sitemap must not be the sole discovery source, because an omitted new page must still be detected.
- Keep discovery rules centralized and covered by tests for root pages, nested pages, newly added pages, excluded files, and renamed or removed pages.
- Automatically maintain sitemap entries from the same discovered page set. Remove the existing hardcoded page-path, title, and summary mappings from sitemap maintenance when implementing this change. Preserve page-specific last-modified date behavior where it can be derived reliably from Git history.
- Keep the technical validator read-only and separate from sitemap/feed maintenance: it validates the resulting sitemap but does not generate or edit it. Update the existing sitemap-maintenance workflow rather than creating a duplicate maintenance workflow.
- Separate blocking errors from non-blocking warnings. Errors fail the validation workflow; warnings are reported but do not fail it.
- Missing Open Graph or Twitter/X sharing metadata is a warning, not a blocking error.
- Keep the validator separate from existing formatting, auto-formatting, stylesheet-cache, and IndexNow behavior. Do not duplicate or alter those workflows as part of validator implementation.

### Audience research constraints

- Run only through an explicit manual request; do not schedule recurring research.
- Investigate relevant audiences, their needs, search intent, query/keyword opportunities, competitor positioning, and website content gaps.
- Use Google Search Console and Bing Webmaster Tools performance data when access and relevant data are available. Also consider public search research across multiple accessible search engines and competitor websites/listings.
- Keep source-specific metrics separate. Do not present data from one search engine as universal search demand.
- Clearly distinguish verified performance data from estimates, search-result observations, and hypotheses. Identify the source and limitations of evidence behind recommendations.
- Map opportunities to relevant existing pages or explain why a genuinely useful new page may be warranted.
- Prioritize recommendations by relevance to LiveStagix's actual product and audience, not search volume alone.
- Preserve the product distinction: LiveStagix prepares and optimizes existing or built-in wallpaper content for the Android live-wallpaper experience; it is not a wallpaper maker or generator.
- Research may compare with previous findings when useful, but a large historical database or mandatory retention system is not required by this decision.
- Do not impose an arbitrary execution-time limit. A research run may take the time needed to complete its requested scope; report genuine access failures or incomplete research transparently.
- Research produces recommendations only. Do not change website content, metadata, or structure without the user's explicit approval.

**Implementation status:** These are approved project decisions, not claims that either capability has been implemented. Detailed implementation and verification work belongs in `docs/IMPLEMENTATION.md`.


## 10. Automatic published-page discovery

**Decision date:** 2026-12-12

**Status:** Approved after repository investigation. This defines the page-discovery convention for the SEO and page-maintenance work; implementation has not started.

**Problem addressed:** The sitemap-maintenance and stylesheet-cache workflows each maintain their own hardcoded list of the five current pages. Those lists can become stale when a page is added, renamed, or removed. The SEO validator must also discover pages independently of the sitemap so missing sitemap entries cannot hide pages.

### Page-source eligibility

- The initial discovery scope is authored `.html` files in the repository. Markdown pages and other extensions are outside this first implementation and must not be silently treated as supported.
- A candidate content page must begin with a Jekyll YAML front-matter block, with the opening delimiter on the first line. HTML without front matter is a static resource, not a content page for this inventory. This deliberately excludes the current Google verification HTML file without relying on a growing list of verification filenames.
- Ignore paths excluded by the repository's current default Jekyll behavior, including hidden/dot-prefixed paths, underscore-prefixed paths, `vendor/`, and `node_modules/`. Do not add broad exclusions for ordinary directories such as `public/` or a generically named `drafts/` unless actual publishing configuration or a separately approved convention requires them.
- The repository currently has no root `_config.yml` and no `.nojekyll`; do not invent custom Jekyll configuration as part of discovery.
- New authored HTML content pages must include front matter. A page must not be excluded merely because its filename or directory is unfamiliar.

### Public URL resolution

- Without a custom permalink, derive the output path from the source path. Root `index.html` maps to `/`; a nested `section/index.html` maps to `/section/`; another HTML file retains its path and `.html` extension.
- Support a single, simple, static, root-relative `permalink` scalar in front matter. Quoted and unquoted scalar values may be accepted. Normalize a permalink ending in `/index.html` to its directory URL.
- Reject absolute URLs, protocol-relative values, query strings, fragments, traversal segments, Liquid/template expressions, multiple permalink declarations, and other unsupported or ambiguous permalink forms. Report a discovery error rather than guessing.
- Encode source-path URL segments consistently when deriving URLs. Do not double-encode existing valid percent escapes in a custom permalink.
- Use the site's established public origin, `https://livestagix.github.io`, when constructing absolute sitemap/feed URLs. Keep the origin in one shared configuration constant, not repeated page mappings.
- Detect collisions after URL normalization. Two source files must never silently resolve to the same public URL.

### Discovery and metadata behavior

- Discover pages from repository source independently of `sitemap.xml`, `feed.xml`, or any other generated discovery resource.
- Use the same discovered page records for the technical validator, sitemap/feed generator, and stylesheet-cache maintenance.
- Read document title and meta description from each page's HTML for feed metadata. Do not keep separate page-path-to-title or page-path-to-summary dictionaries, and do not invent fallback copy when metadata is absent.
- Keep the validator read-only. It reports discovery errors and compares the independently discovered URL set with the primary sitemap; it never repairs or generates discovery files.
- The maintenance workflow generates the approved page-list outputs from the discovered set. The validator and generator may share discovery, but must remain separate commands and workflow responsibilities.

### Last-modified dependencies

- Derive a page's last-modified date from its own source history and the history of dependencies that actually affect that page.
- Detect shared Liquid includes referenced by each page and local shared assets referenced by its markup where this can be done reliably.
- For runtime/data dependencies that cannot be inferred reliably from static markup (the homepage's `release.json` dependency is the known example), support a generic per-page front-matter dependency declaration. Do not reintroduce a page-URL-to-file mapping in Python.
- A dependency declaration must be validated: referenced paths must exist and remain inside the repository. Invalid declarations must not silently produce misleading dates.
- Do not update every page's `lastmod` for a change that cannot affect that page.

### Workflow scope

- Adapt the existing sitemap-maintenance workflow; do not create a duplicate maintenance workflow.
- Reuse shared discovery in the existing stylesheet-cache workflow to eliminate its duplicate page inventory.
- Keep source formatting/auto-formatting and IndexNow behavior outside this approved discovery implementation. Their page-specific logic may be reviewed later as a separate scoped change.
- Generate `sitemap.xml`, `feed.xml`, `rss.xml`, and `sitemap.txt` from the discovered page set. Keep `sitemap-index.xml` as the stable pointer and `llms.txt` editorially curated.
- Preserve `pages-map.xml` unchanged until its purpose or external consumer is understood.

**Alternatives considered:** Keeping separate page lists in each workflow was rejected because it duplicates the inventory and is the source of drift. Treating every HTML file as a page was rejected because static verification/resource files are also published. Using the sitemap itself as the page inventory was rejected because a missing sitemap entry would then be invisible to validation.

**Trade-offs:** Front matter becomes the explicit convention for new authored HTML pages. The first implementation is intentionally limited to HTML and simple static permalinks; broader Jekyll features or Markdown page support require a later deliberate extension.

**Affected systems:** Shared page discovery, technical SEO validation, sitemap/feed maintenance, and stylesheet-cache synchronization. No website code or workflow has been changed by recording this decision.
