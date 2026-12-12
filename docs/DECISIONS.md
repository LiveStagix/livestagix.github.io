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
