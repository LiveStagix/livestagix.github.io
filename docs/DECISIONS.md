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
