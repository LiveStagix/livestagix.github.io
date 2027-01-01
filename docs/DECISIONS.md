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

**Current decision:** Shared navigation and footer are maintained through the Jekyll includes in `_includes/`. The public pages do not load a behavioral analytics or session-recording include.

**Evidence:** The five page sources include the shared header and footer. The former Microsoft Clarity include has been removed.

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

**Resolved (2026-12-12):** Git history identifies `pages-map.xml` as an alternate sitemap filename created for an indexing test. The user confirmed that the test failed. Repository inspection found no internal consumer or automation dependency, so the file was retired from `Development`; it was not added to sitemap generation or validation.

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
- Use an engine-agnostic core methodology for audience needs, search intent, query/keyword opportunities, competitor positioning, content gaps, and technical discoverability. The methodology must not depend on one search provider.
- Cover traditional web search across multiple accessible engines through public-result research. Use provider-specific webmaster/performance data when access and relevant data are available. Google Search Console and Bing Webmaster Tools are the selected primary first-party webmaster sources for the current operating scope, as finalized in section 15. They are not assumed to represent every market or search engine; other providers may be considered only when a specific research need justifies them.
- Include AI-powered search and answer engines from the beginning as a separate discovery category. Research relevant brand/product mentions, citations or linked sources, answer visibility, and query contexts where these can be observed reliably. Do not assume conventional ranking, impression, click, or search-volume metrics are available or comparable for these surfaces.
- Keep source-specific traditional search metrics separate. Do not present data from one engine as universal search demand or combine provider metrics with different definitions.
- Keep AI-search/answer-surface observations separate from conventional web-search performance metrics. Identify the platform and observation method; do not call an observed mention or citation a measured ranking unless the source supplies that metric.
- Clearly distinguish verified performance data, estimates, public search-result observations, sampled AI-generated answers, and hypotheses. Identify sources, collection dates where relevant, and evidence limitations.
- Map opportunities to relevant existing pages or explain why a genuinely useful new page may be warranted.
- Prioritize recommendations by relevance to LiveStagix's actual product and audience, not search volume alone.
- Preserve the product distinction: LiveStagix prepares and optimizes existing or built-in wallpaper content for the Android live-wallpaper experience; it is not a wallpaper maker or generator.
- Research may compare with previous findings when useful, but a large historical database or mandatory retention system is not required by this decision.
- Do not impose an arbitrary execution-time limit. A research run may take the time needed to complete its requested scope; report genuine access failures or incomplete research transparently.
- Research produces recommendations only. Do not change website content, metadata, or structure without the user's explicit approval.

**Implementation status:** The technical validator and its automatic read-only workflow are implemented. Repository verification run [49060865753](https://github.com/LiveStagix/livestagix.github.io/actions/runs/49060865753) completed successfully on Development commit `d98cecbc866047824cfecac5334e0444f4bdf7dc`, with all 15 substantive steps passing and zero technical SEO errors or warnings. Its log contained a Git default-branch initialization hint from a temporary-repository test; the test correction is now on `Development` and the candidate must be reverified. Manual audience-focused research remains deferred until after deployment and manual-only. Detailed status and verification results belong in `docs/IMPLEMENTATION.md`.


## 10. Automatic published-page discovery

**Decision date:** 2026-12-12

**Status:** Approved after repository investigation. The shared discovery implementation is implemented on `Development`; URL-encoding and metadata-conflict regression fixes are included and passed repository verification in run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125).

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
- At the time of this initial implementation, preserve `pages-map.xml` pending a separate purpose/consumer investigation. This temporary preservation was superseded by section 13 after the failed indexing-test purpose was confirmed.

**Alternatives considered:** Keeping separate page lists in each workflow was rejected because it duplicates the inventory and is the source of drift. Treating every HTML file as a page was rejected because static verification/resource files are also published. Using the sitemap itself as the page inventory was rejected because a missing sitemap entry would then be invisible to validation.

**Trade-offs:** Front matter becomes the explicit convention for new authored HTML pages. The first implementation is intentionally limited to HTML and simple static permalinks; broader Jekyll features or Markdown page support require a later deliberate extension.

**Affected systems:** Shared page discovery, technical SEO validation, sitemap/feed maintenance, and stylesheet-cache synchronization. No website code or workflow has been changed by recording this decision.


## 11. Shared page-discovery implementation design

**Decision date:** 2026-12-12

**Status:** Approved implementation design. The shared discovery module, generator, tests, existing sitemap/stylesheet workflow adaptations, and read-only technical SEO validator are implemented on `Development` and passed repository verification in run [48989743125](https://github.com/LiveStagix/livestagix.github.io/actions/runs/48989743125), including 67 passing tests.

**Problem addressed:** Section 10 establishes which files are published pages. This section defines how the shared discovery module, last-modified dependency tracking, and the two maintenance workflows will implement those rules without reintroducing page-specific inventories.

### Shared module and page records

- Add `scripts/site_pages.py` as the single implementation of page discovery, URL resolution, metadata extraction, stylesheet-reference discovery, and last-modified dependency resolution.
- Keep the public site origin `https://livestagix.github.io` in one module-level constant.
- Return structured page records containing at least the source path, resolved public URL, document title, meta description, stylesheet references, and validated dependency paths.
- Do not maintain page-path-to-title, page-path-to-summary, page-path-to-stylesheet-count, or page-URL-to-dependency dictionaries.
- Use Python's standard library only. Do not add a YAML parser or another third-party dependency for this first implementation.

### Discovery diagnostics and title declarations

- Provide a tolerant discovery entry point for the validator that continues analyzing eligible pages after an individual page fails. Return valid page records and all independent discovery errors in one result.
- Keep the existing strict discovery entry point for generation and maintenance. It must raise a combined error when any page or URL collision is invalid, so maintenance cannot publish a partial page inventory. The generator must additionally reject missing or conflicting title declarations before building feed resources.
- Do not reject a page during shared discovery solely because its HTML title is missing or repeated. Preserve each title declaration in the page record so the validator can distinguish missing/empty titles from conflicting declarations.
- Identical repeated title values are not a conflict. Different values, including an empty declaration paired with a non-empty declaration, are a blocking title conflict.
- Continue treating conflicting meta-description declarations and invalid dependencies as discovery errors.

### Front matter dependency declaration

- Use a generic per-page front-matter field named `lastmod_dependencies`.
- Its initial supported syntax is a YAML block list of repository-relative file paths, for example:

  ```yaml
  ---
  layout: null
  lastmod_dependencies:
    - release.json
  ---
  ```

- The first implementation accepts only simple, unquoted or quoted path items in this list. Reject duplicate declarations, inline lists, nested structures, Liquid expressions, absolute paths, traversal outside the repository, missing files, and unsupported syntax with a clear discovery/dependency error.
- The homepage will declare `release.json` through this field. No page URL or page filename mapping is permitted in Python.
- Paths are resolved relative to the repository root, not relative to the page directory.

### Dependency resolution and lastmod

- Always include each page's own source file in its dependency set.
- Parse Liquid `include` references in each page and recursively in included files under `_includes/`. Track each referenced include once. A missing include, include escaping the allowed include directory, or include cycle is an explicit dependency error; do not silently omit it.
- Inspect local HTML asset references in supported `link`, `script`, and media/image `src`/stylesheet `href` attributes. Resolve root-relative and page-relative repository paths, ignore external URLs, data URLs, fragments, and non-file navigation links, and track existing local files that can be resolved unambiguously.
- Do not recursively parse CSS `url()`, JavaScript runtime fetches, dynamically constructed paths, `srcset`, or arbitrary runtime behavior in this first version. Such dependencies must be declared explicitly when they affect page content or presentation and cannot be inferred reliably.
- Validate every inferred or declared dependency: it must resolve to an existing file inside the repository. Ambiguous or invalid supported references must produce a clear error rather than a guessed date.
- Determine a page's last-modified timestamp from the latest Git commit affecting any file in that page's resolved dependency set. Preserve page-specific dates; a change to one dependency must not update unrelated pages.
- Use the resulting timestamp consistently for the sitemap date and feed entry update time.

### Stylesheet-cache maintenance

- Adapt `.github/workflows/sync-stylesheet-cache.yml` to consume the page records from `site_pages.py`.
- Discover local references resolving to the shared root `styles.css`; do not maintain expected per-page reference counts or a page inventory.
- Update the existing `v` query parameter on every discovered shared stylesheet reference, including preload references. Preserve the relative/absolute path form and other query parameters.
- Fail safely if a discovered shared stylesheet reference cannot be updated unambiguously. Do not rewrite unrelated links or page content.
- Run the workflow when `styles.css` changes or an HTML source changes, so a newly added or changed page is checked. Keep its bounded retry/reset-and-regenerate behavior for concurrent pushes.

### Discovery-resource generator

- Add `scripts/update_site_discovery.py` and adapt the existing `update-sitemap-lastmod.yml`; do not create a second sitemap-maintenance workflow.
- Generate `sitemap.xml`, Atom `feed.xml`, RSS `rss.xml`, and `sitemap.txt` from the same discovered page records and their validated timestamps.
- Use HTML title and meta description values for feed entries. Missing metadata remains a validator finding; the generator must not invent page-specific fallback copy.
- Keep `sitemap-index.xml` unchanged as the stable pointer and keep `llms.txt` editorially curated. `pages-map.xml` was left untouched during this implementation and was later retired under the separate decision in section 13.
- Because front matter may declare dependencies at arbitrary repository paths, run the generator on every push to `main` rather than relying on an incomplete hardcoded path filter. The generator must be idempotent and commit only when generated output changes.
- Preserve write permissions only for this maintenance workflow. The technical validator remains a separate read-only workflow.

### Technical validator and workflow boundaries

- Implement `scripts/seo_validator.py` and `.github/workflows/seo-validation.yml` as specified in section 9. The workflow runs on pushes to `main` and pull requests targeting `main`, uses read-only permissions, installs no third-party packages, and has a five-minute timeout.
- The validator imports the shared discovery implementation but never invokes the generator or writes repository files.
- The stylesheet-cache workflow uses shared discovery only for page and stylesheet-reference identification; it does not generate sitemap/feed resources.
- Keep `check-source-format.yml`, `auto-format-website.yml`, and IndexNow page-notification behavior unchanged in this implementation. Their explicit file allowlists and notification mappings require separate review.

### Tests and verification

- Use standard-library `unittest` tests with temporary repository fixtures; do not require a full Jekyll build or network access for unit tests.
- Add `tests/test_site_pages.py`, `tests/test_site_discovery.py`, and `tests/test_seo_validator.py`.
- Cover discovery, URL/permalink validation, metadata extraction, aggregated independent discovery failures, repeated/conflicting title declarations, recursive includes, include failures/cycles, local asset resolution, explicit dependency validation, per-page Git dependency selection, stylesheet reference updates, all four generated outputs, validator severity behavior, sitemap and robots rules, and validator read-only behavior.
- Before enabling workflow writes, compare generated outputs with the current repository resources and inspect the complete diff. Verify a newly added fixture page flows through discovery and all applicable maintenance outputs without a page-specific mapping.
- Do not change the website's public page structure, Jekyll configuration, framework, or publishing branch as part of this work.

**Alternatives rejected:** A separate inventory per workflow was rejected because it recreates the current drift problem. A full YAML/Jekyll parser or a Jekyll build dependency was rejected for this first lightweight implementation. Guessing dynamic JavaScript dependencies was rejected because static analysis cannot reliably identify arbitrary runtime behavior.

**Trade-offs:** The first dependency resolver deliberately supports a documented subset of front matter and local asset syntax. Unsupported or ambiguous cases fail visibly and can be extended later through a separate decision. Running the discovery generator on every main-branch push costs a small amount of Actions time but avoids missing arbitrary declared dependency changes.

**Affected files:** New shared module, generator, validator, three test modules, and validator workflow; adapted sitemap/feed and stylesheet-cache workflows; documentation updates. Existing page content and the publishing configuration remain unchanged.


## 12. Dependency-aware IndexNow page selection

**Decision date:** 2026-12-12

**Status:** Approved and implemented on `Development`. This decision supersedes the earlier section 11 statement that IndexNow page-notification behavior would remain unchanged during shared discovery work.

**Problem addressed:** The source-format workflow maintained a separate hardcoded mapping from changed page paths to public URLs. It could become stale when pages were added, renamed, assigned custom permalinks, or gained dependencies. Shared page discovery already resolves each page's public URL and validated source/dependency set; IndexNow should consume that same information.

### Decision

- Add `scripts/site_indexnow.py` to map changed repository paths to affected discovered page URLs.
- Reuse strict `discover_pages()` and each `Page.dependencies` set. Do not introduce another page-path-to-URL or page-path-to-dependency mapping.
- A changed page source selects its own public URL.
- A changed dependency selects every discovered page whose dependency set contains that path.
- New pages are included automatically. A deleted page has no current URL to submit; renamed pages are selected through their new path in the Git diff.
- Keep explicit all-pages selection for global layout/configuration changes and the existing notification infrastructure triggers that can affect all public pages.
- Keep IndexNow notification restricted to pushes to `main`.
- Preserve the existing key-file verification, request payload, endpoint, and accepted HTTP status handling.
- If strict discovery fails, fail the selection step and do not submit a partial or empty URL list as though selection succeeded.
- Keep formatting and auto-format file allowlists unchanged; these are safe-write boundaries, not page inventories.

### Alternatives considered

- Retaining the hardcoded mapping was rejected because it duplicates URL knowledge and can drift from shared discovery.
- Submitting every page for every relevant change was rejected because it creates unnecessary notifications and loses page-specific dependency behavior.
- Reading the sitemap as the only URL inventory was rejected because it can be stale or omit a newly added page. The sitemap remains a deliberate all-pages source only where the existing global notification policy requires it; normal selection is source-discovery based.

### Trade-offs and limitations

- The selector uses the dependency coverage supported by `site_pages.py`. Dynamic JavaScript behavior, CSS imports/URLs, and other unsupported runtime dependencies remain outside automatic inference and must be declared or handled through an existing global trigger where appropriate.
- A removed page URL is not submitted because it is no longer present in current source discovery. IndexNow is used here for changed current URLs, not as a URL-removal protocol.
- Strict discovery means an unrelated broken page or dependency can block notification selection. This is intentional: submitting a partial URL set could conceal a source integrity problem.

### Affected files

- `scripts/site_indexnow.py`
- `tests/test_site_indexnow.py`
- `.github/workflows/check-source-format.yml`
- `docs/STRUCTURE.md`
- `docs/IMPLEMENTATION.md`

No public page content, publishing configuration, formatter allowlist, or `main` branch behavior was changed.


## 13. Retire the failed alternate sitemap experiment

**Decision date:** 2026-12-12

**Status:** Approved and implemented on `Development`.

**Context:** `pages-map.xml` was created in commit `3c2dd97f58869f2b17181f20f1051489a73e352a` with the commit message “Add alternate sitemap filename for indexing test”. The user confirmed that the indexing test failed and the file was not updated because it did not work. Repository inspection found no functional in-repository consumer: `robots.txt` declares only `sitemap.xml`, `sitemap-index.xml` points only to `sitemap.xml`, and no generator, validator, or workflow reads `pages-map.xml`.

### Decision

- Delete the failed experimental `pages-map.xml` from `Development`.
- Do not add it to shared page discovery, sitemap generation, validation, or any workflow.
- Keep the canonical `sitemap.xml`, `sitemap-index.xml`, `sitemap.txt`, Atom feed, RSS feed, and `robots.txt` unchanged.
- Leave `main` untouched; production changes remain subject to the normal reviewed promotion process.

**Rationale:** The alternate file duplicated the primary sitemap, had stale last-modified values, and no longer served its failed test purpose. Retaining an unmaintained duplicate would create ambiguity about which sitemap is authoritative.

**Verification:** Confirm the file is absent on `Development`, no current source or documentation treats it as an active resource, canonical sitemap resources remain unchanged, and the final diff contains only the approved deletion and documentation corrections.

**Affected files:** `pages-map.xml`, `docs/STRUCTURE.md`, `docs/IMPLEMENTATION.md`, and `docs/DECISIONS.md`.

## 14. Provider-independent audience-focused SEO research architecture

**Decision date:** 2026-12-13

**Status:** Approved for documentation and future planning. This decision defines the research architecture; it does not authorize provider connections, paid research, new workflows, website changes, or data collection.

**Problem addressed:** The audience-focused research capability must cover multiple traditional search engines and AI-powered discovery surfaces without making its methodology, evidence model, or execution dependent on one SEO platform, search engine, or AI provider.

### Core architecture

- Keep the research methodology provider-independent. Research objectives, audience and intent analysis, query discovery, competitor analysis, content-gap analysis, prioritization, and reporting must remain usable when any individual provider is unavailable or replaced.
- Treat providers as optional evidence sources, not as the research system or its source of truth. No single SEO platform, search engine, webmaster service, analytics product, or AI service is mandatory.
- Organize evidence into distinct categories:
  1. Traditional public search discovery and result observations across multiple accessible web search engines.
  2. First-party search and website performance data supplied by webmaster and analytics services when authorized and available.
  3. AI-powered search and answer-surface observations, kept distinct from conventional search metrics.
  4. External audience, keyword, competitor, backlink, and market research.
- A research report may combine findings from multiple providers, but it must preserve each finding's original source, definition, collection method, and limitations.
- Missing access to one provider must be reported as a coverage limitation, not treated as a reason to stop otherwise useful research or to substitute another provider's data as though it were equivalent.

### Provider selection and interchangeability

- Evaluate a provider only against a defined research need. Record its actual capabilities, engine/platform and geographic/language coverage, freshness, collection method, permissions, export/API availability, cost, usage limits, and known limitations.
- Distinguish first-party measured data, third-party estimates, public result observations, and sampled responses. Provider marketing claims do not establish that a metric is available, comprehensive, or comparable.
- Prefer direct first-party sources for the performance data they own when access is authorized. Use third-party tools for the additional capabilities they demonstrably provide, not as substitutes for source-specific first-party metrics.
- The selected primary first-party webmaster sources for the current operating scope are Google Search Console and Bing Webmaster Tools. Use each for its own search ecosystem; this selection is a practical starting scope, not a claim that Google and Bing cover every country or search engine.
- Keep provider-specific adapters and credentials separate from the common research methodology and report format. Replacing or disconnecting a provider must not require redesigning the research framework.
- OpenSEO and other SEO platforms are optional providers. No project, integration, subscription, paid query, or scheduled tracking is required by this architecture.
- Do not connect accounts, grant permissions, incur charges, or enable provider-side tracking without the user's explicit authorization.

### Evidence and metric integrity

- Preserve the source's original metric name, value, unit, and definition. Do not normalize unlike metrics into a fabricated universal search-performance, demand, or visibility score.
- Keep traditional search metrics separate by originating engine, property, report type, and definition. For example, impressions, clicks, click-through rate, average position, and estimated search volume must retain their source context.
- Keep AI visibility observations separate from traditional search performance. A mention, citation, linked source, or sampled answer is not a conventional ranking, impression, click, or search-volume measurement unless the source explicitly defines and supplies that metric.
- Where relevant, record at least: source/provider; research category and platform; original metric or observation; definition; collection method; collection date/time; country/market; language; device or interface context; query/prompt; sample size or coverage; confidence; and limitations.
- Label evidence as first-party measured data, third-party estimate, public search-result observation, sampled AI response, or hypothesis as applicable. Do not present estimates or limited samples as verified facts.
- Preserve raw source exports or references when practical and authorized. Do not silently discard missing rows, API limits, sampling rules, or provider-side filtering.
- Do not compare figures across sources unless their definitions, time windows, markets, and collection methods make the comparison defensible. Explain any remaining mismatch.

### Coverage and global research

- Research multiple accessible traditional search engines where relevant to the objective and target market. Do not assume that one engine's results or performance data represent the whole market.
- Select engines and providers according to audience geography, language, device context, and available evidence. A provider's absence from a market must be recorded; it must not be hidden by a global aggregate.
- Record which relevant platforms were examined, which were unavailable, and which were intentionally out of scope for each research run.
- Treat global coverage as a set of market-specific observations where evidence permits, not as an unsupported claim that every country, language, or engine was covered.

### AI-powered search and answer-surface observations

- Include relevant AI-powered search and answer platforms as a separate research category from the beginning.
- Use repeatable, explicitly recorded questions/prompts that reflect real audience needs and product-relevant intent. Where practical, keep a stable comparison set and separately label newly added exploratory prompts.
- Record the platform, model/version when exposed, market, language, interface or collection method, prompt, collection date, response availability, LiveStagix mention, website citation/link, answer context, and relevant competing products.
- Treat results as samples affected by model changes, personalization, account state, geography, interface, and time. A failed or unavailable check is not evidence that LiveStagix is absent.
- Do not claim universal AI visibility, search volume, or ranking from a small prompt sample. Report sample size, repetition, and limitations.

### Execution, privacy, and change control

- Start audience-focused research only after an explicit user request. Do not create scheduled, recurring, push-triggered, or pull-request-triggered research.
- The research framework may use ChatGPT, direct provider interfaces, APIs, exports, or optional connected tools as appropriate. The execution interface must not determine or narrow the research methodology.
- Keep technical SEO validation separate: its existing automated workflow remains read-only and does not become an audience-research runner.
- Research produces findings and recommendations only. Do not edit public pages, metadata, source files, discovery resources, or workflows without separate explicit approval.
- Do not commit private account data, credentials, raw webmaster exports, or detailed performance reports to the public website repository by default. Retain reports in a user-controlled/private location when requested.
- Do not incur paid research costs, subscribe to a service, or enable tracking without explicit approval for that action. Report expected costs and free alternatives before requesting approval.
- Do not impose an arbitrary research execution-time limit. Report incomplete coverage and genuine access failures transparently.

### Alternatives rejected

- Making one SEO platform the central research system was rejected because its engine coverage, metrics, pricing, and availability would constrain the methodology and create provider lock-in.
- Treating one search engine's webmaster data as global search performance was rejected because it represents only that provider's reporting scope.
- Combining traditional search metrics and AI answer observations into one visibility score was rejected because the underlying measurements are not equivalent.
- Requiring a permanent historical database or public-repository report archive was rejected because it adds maintenance and privacy costs before a demonstrated need exists.

### Consequences and implementation boundary

- The research specification and evidence format are shared across providers; integrations are optional and replaceable.
- Provider coverage, access, and cost must be investigated before selecting or connecting tools.
- Initial implementation should favor a manually operated workflow and lightweight report format. Add provider-specific adapters only where they materially improve evidence quality or reduce repeated manual effort.
- This decision does not approve any provider connection, project creation, API integration, workflow, paid usage, scheduled tracking, or website modification.

**Affected documentation:** `docs/DECISIONS.md` and `docs/IMPLEMENTATION.md`. No website source, configuration, workflow, generated resource, or production branch change is authorized by this decision.


## 15. Google and Bing as the primary webmaster data sources

**Decision date:** 2026-12-13

**Status:** Approved. Google Search Console and Bing Webmaster Tools are the two primary, free first-party webmaster platforms for LiveStagix's current SEO research. No other country-specific webmaster platform is part of the default setup.

**Problem addressed:** The research plan needs a small, manageable set of trustworthy first-party search-performance sources without requiring paid SEO platforms or separate webmaster accounts for every country.

### Selected platforms and responsibilities

- **Google Search Console (GSC):** Use Google's own reports to understand how people discover LiveStagix through Google Search. Review queries, pages, clicks, impressions, click-through rate, average position, search appearance, and available indexing/page-experience reports as relevant to a research question.
- **Bing Webmaster Tools (Bing WMT):** Use Bing's own reports to understand discovery through Bing. Review search performance, queries, pages, clicks, impressions, click-through rate, average position, available keyword research, crawl/indexing diagnostics, and AI Performance reporting where the account and report support it.
- Both platforms are free to use for the approved scope. Account registration, site ownership verification, and any provider-specific eligibility requirements still apply. Do not assume every report, API, or feature is available in every account or market.
- Keep GSC and Bing WMT metrics separate. Their data coverage, definitions, reporting windows, and sampling may differ; do not add their clicks, impressions, positions, or query counts into a combined score.

### How the platforms will be used

1. **Establish a baseline:** After the user has independently completed account access and site verification, review the available historical period in each platform. Record the date range, property, filters, and report used.
2. **Find real audience queries:** Identify queries that already lead people to LiveStagix, including relevant impressions with weak click-through or positions that suggest an opportunity. Review the associated landing pages before recommending changes.
3. **Find page-level opportunities:** Compare queries and landing pages within each engine. Identify pages that attract relevant impressions, pages with clicks, and relevant topics for which the site has little or no observed visibility. Absence from a limited report is not proof that no demand exists.
4. **Investigate keyword opportunities:** Use Bing Webmaster keyword research as a supplementary source where useful. Use GSC's query data as observed Google performance, not as a complete keyword-volume database. Use public search research and other free evidence for questions neither platform answers.
5. **Check technical discovery:** Use each platform's indexing, crawl, and diagnostics reports when investigating a specific discovery problem. The existing repository SEO validator remains the automated source-level check; webmaster reports complement it and do not replace it.
6. **Review AI citations separately:** Use Bing AI Performance observations when available. Record the report's scope and limitations. Keep AI citations separate from conventional search clicks, impressions, and rankings.
7. **Make recommendations:** Produce a concise report with evidence by platform, affected existing page, recommended action, confidence, and limitations. Website changes still require separate user approval.

### Scope, cost, and exclusions

- Keep the common research method provider-independent, but use Google and Bing as the default first-party data sources for this operating scope.
- Public-result research may examine other accessible search engines when a specific audience or market justifies it. Do not create additional webmaster accounts or country-specific integrations by default.
- No Baidu integration is planned. Its Chinese-language platform and account workflow are outside the chosen maintenance scope.
- Do not add paid SEO platforms, subscriptions, credit-based research, or paid API usage. If a future task cannot be completed with free sources, explain the gap and offer a free alternative rather than incurring a charge.
- Do not connect accounts, request permissions, or configure data collection on the user's behalf without separate explicit authorization.
- Do not create scheduled research, automatic rank tracking, new GitHub Actions workflows, or website tracking changes for these platforms.
- Do not store credentials, private account data, or raw webmaster exports in the public repository.

**Rationale:** GSC and Bing WMT provide direct data from two major search ecosystems at no platform cost. Limiting the default setup to these two avoids an unmanageable country-by-country tool list while retaining a way to identify market-specific gaps through manual research.

**Affected documentation:** `docs/DECISIONS.md` and `docs/IMPLEMENTATION.md`. No website source, search resource, workflow, account connection, or production branch change is authorized by this decision.


## 16. Deployment before further website expansion

**Decision date:** 2026-12-13

**Decision:** Prioritize completing verification and deploying the current agreed website scope before starting additional page or content projects.

**Problem addressed:** The pre-deployment scope has expanded through several rounds of SEO, documentation, and page-copy work. Continuing to add new projects risks delaying publication of the improvements already completed.

**Scope boundary:**

- Finish and review the current approved website changes on `Development`.
- Run the agreed final verification against the actual pre-deployment candidate after the remaining content work is frozen. Run [49060865753](https://github.com/LiveStagix/livestagix.github.io/actions/runs/49060865753) passed all 15 substantive steps on commit `d98cecbc866047824cfecac5334e0444f4bdf7dc`, but its log included a Git default-branch initialization hint from a temporary-repository test. The test correction is now on `Development` in commit `753b1609baf615897b35994d50544db30916fa18`; rerun verification after this fix and the deployment-preparation documentation updates.
- Reconcile and promote the reviewed candidate to `main` only through the established publishing process and with the user's explicit approval.
- Do not add a Technical Capabilities page, expand audience-focused SEO research, or introduce other new content work before deployment.
- Revisit the Technical Capabilities page after deployment. Its need and content should then be reassessed against the published Home, User Guide, and About pages and verified LiveWP Stable capabilities.

**Alternatives considered:** Add the Technical Capabilities page before deployment, or defer it. Deferral is selected because the existing pages and approved copy changes are sufficient to proceed toward deployment; the proposed page is not a release blocker.

**Affected files and systems:** This decision governs website scope and sequencing. It does not itself change published page structure, website behavior, workflows, or the production branch.


## 17. Automated browser UI auditing

**Decision date:** 2026-12-26

**Status:** Approved for implementation on `Development`.

**Problem addressed:** Source formatting and technical SEO checks do not execute the website in a browser. They cannot establish that published pages render, remain within the viewport, expose working interactions, or satisfy automated accessibility rules.

### Decision

- Add an isolated Playwright Test environment under `tests/ui/`, with pinned Playwright and axe-core dependencies.
- Build the repository with the GitHub Pages Jekyll build action before browser testing. Do not serve raw Liquid templates as though they were rendered pages.
- Run Chromium checks against all five published pages.
- Cover page smoke checks, shared navigation/footer presence, first-party page links, mobile/tablet/desktop horizontal overflow, mobile navigation behavior, footer disclosure and homepage FAQ behavior, User Guide table-of-contents targets, homepage release selection/checksum display, Security package metadata, browser exceptions, same-origin console errors, same-origin failed requests, and WCAG 2.1 A/AA axe checks.
- Mock the homepage release metadata and Security release/status responses in browser tests. These fixtures make UI behavior deterministic and keep external release-service availability separate from the UI result.
- Run the audit on pushes to `Development` and `main`, pull requests targeting `main`, and manual dispatch. Cancel superseded runs for the same ref.
- Keep the workflow read-only, bounded, and independent of deployment. Retain failure diagnostics for a short period.
- Do not change published page content, styles, shared runtime scripts, or production behavior as part of auditor implementation.
- Provide an opt-in manual capture of full-page mobile and desktop screenshots for all five pages. Use the resulting artifact for baseline review. Implement visual-regression comparisons only after the images are reviewed and explicitly approved; baselines must not be updated automatically.

### Alternatives rejected

- Testing raw source files directly was rejected because Liquid front matter and includes must be processed to represent the pages GitHub Pages publishes.
- Using live release APIs as the expected data source for every test was rejected because service availability and changing release metadata would make UI tests nondeterministic.
- Treating source formatting or static SEO validation as a substitute for browser execution was rejected because neither exercises browser layout or interaction behavior.

### Verification boundary

A passing automated audit establishes only the checks it actually runs in its configured Chromium environment and controlled test data. It does not prove rendering on every browser/device, verify live release-service health, or replace manual visual review. Visual regression remains a separately documented phase.

**Affected files:** `tests/ui/`, `.github/workflows/ui-audit.yml`, `docs/STRUCTURE.md`, and `docs/IMPLEMENTATION.md`. No website runtime source or production publishing configuration is changed.


## 17. Use the configured LiveStagix custom domain as the canonical site origin

**Decision date:** 2026-12-31

**Decision:** Use `https://livestagix.devdas74.com` as the single public origin for LiveStagix page discovery, canonical metadata, social metadata, generated sitemap/feed URLs, and site navigation.

**Problem addressed:** The repository's configured custom domain was already `livestagix.devdas74.com`, but its shared discovery origin, canonical metadata, generated discovery resources, and absolute internal links still identified `livestagix.github.io`. This could split canonical identity and cause future sitemap/feed maintenance to regenerate the old hostname.

**Implementation constraints:**
- Keep the origin in `scripts/site_pages.py`; the generator and validator must consume that shared constant.
- Keep every published page's canonical URL equal to its discovered public URL.
- Keep sitemap, feeds, robots, social metadata, shared navigation, and curated discovery guidance aligned to the same host.
- Preserve the existing GitHub Pages publishing branch and custom-domain DNS configuration.
- Develop and verify on `Development`; promote through a reviewed pull request to `main`. Do not merge or deploy without separate approval.

**Historical context:** Sections 10 and 11 record the earlier discovery design using the GitHub Pages hostname. Those records describe the origin selected at that time; this section supersedes that origin choice without rewriting the historical implementation rationale.

**Affected files:** `CNAME`, five public HTML pages, shared header/footer, `scripts/site_pages.py`, sitemap/feed resources, `robots.txt`, `sitemap-index.xml`, `llms.txt`, SEO/discovery tests, README, and current implementation/structure documentation.

## 18. Keep the public website free of behavioral analytics

**Decision date:** 2026-12-31

**Status:** Approved and implemented on `main`.

**Decision:** Do not load Microsoft Clarity or another visitor-behavior analytics, session-recording, or heatmap service on the public LiveStagix website. Keep the website lightweight and avoid collecting behavioral browsing data without a concrete, approved measurement need.

**Implementation:**
- Remove the Clarity include from all five published pages and delete `_includes/clarity.html`.
- Remove Clarity from the HTML/Liquid formatting allowlists used by the source-format, auto-format, and repository-verification workflows.
- Update the Privacy Policy to state that the website does not currently use a dedicated visitor analytics, session-recording, or heatmap service. Preserve disclosures for Bing, Google Play, GitHub, and other app-related third-party interactions.
- Regenerate sitemap/feed metadata through the existing maintenance workflow; do not hand-edit generated discovery resources.
- Keep search performance research separate from on-site behavioral tracking. Google Search Console and Bing Webmaster Tools remain the selected first-party webmaster sources.

**Reassessment:** Reconsider behavioral analytics only if a specific research question cannot be answered adequately with existing webmaster data or manual research, and only after a separate explicit decision. Removing the website tracker does not delete historical data retained in the Microsoft Clarity account.

**Affected files:** Five public page sources, `_includes/clarity.html`, formatting/verification workflow allowlists, Privacy Policy, and website implementation/structure documentation. No Android app source, app diagnostics, release repository, sitemap index, or IndexNow configuration is changed.
