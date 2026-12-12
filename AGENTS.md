# LiveStagix website repository instructions

These instructions apply to AI coding agents and automated tools working in this repository. They define how agents must work; they are not website architecture or product documentation.

## Documentation first

- Read this file before making repository changes.
- Read `README.md` for the repository entry point and documentation index.
- Read `docs/STRUCTURE.md` before changing pages, shared includes, styles, scripts, assets, SEO/discovery resources, or workflows.
- Read `docs/IMPLEMENTATION.md` when a task depends on existing website functionality or its current implementation status.
- Read `docs/DECISIONS.md` before proposing changes that could alter established architecture, publishing, distribution, or maintenance conventions.
- Inspect the current source and workflow files as well. Documentation is a guide, not a substitute for checking the implementation. If documentation conflicts with source, report the discrepancy and establish the current behavior before editing.
- Keep website structure and implementation explanations in the documentation files. Do not turn this file into a directory map or architecture guide.

## Approval and scope

- Inspect the relevant page, styles, scripts, shared components, workflows, and related pages before proposing a change.
- Do not make a website code or configuration change until the user has approved that specific modification. Explain the finding and smallest proposed change first.
- After approval, make only the changes needed for the task. Do not bundle unrelated redesigns, SEO edits, refactors, documentation rewrites, or content changes.
- Work on the `main` branch. Do not create another deployment branch or change GitHub Pages publishing settings unless explicitly requested.
- Preserve existing behavior, content, responsive layout, visual design, SEO metadata, accessibility, and link destinations unless the approved task specifically changes them.
- If new evidence changes the approved scope or reveals a material risk, stop and explain it before proceeding.
- Inspect the complete final diff for unrelated content or behavior changes.

## Editing principles

- Make the smallest complete change that solves the approved task.
- Preserve existing conventions and avoid introducing dependencies, abstractions, or duplicate workflows without a demonstrated need and explicit approval.
- Do not casually edit or remove search/discovery resources, verification files, release metadata, images, icons, social-preview artwork, or generated assets.
- Treat workflow-generated values as generated. For example, when `styles.css` changes, allow the existing stylesheet-cache workflow to calculate and update the content version; do not guess or hard-code it.
- Do not hand-edit generated or binary assets, build output, caches, or dependency directories unless the task explicitly requires it.

## Readability and formatting are mandatory

- Readability is part of correctness. Never minify, compress, code-golf, or collapse readable HTML, CSS, JavaScript, or Markdown to reduce line count.
- Keep one logical statement or CSS declaration per line. Use consistent indentation, blank lines, and clear grouping.
- Use semantic HTML and descriptive class, ID, and JavaScript names. Avoid cryptic abbreviations.
- Keep JavaScript functions and event handlers easy to scan. Preserve useful comments and explain non-obvious layout, browser, and compatibility decisions.
- Keep CSS rules grouped by component or page section. Preserve existing custom properties and responsive media-query organization.
- Follow `.editorconfig`, `.prettierrc.json`, and `.prettierignore`; do not change formatter settings merely to make a patch pass.
- Use the pinned Prettier and Liquid plugin versions and commands defined by the repository's formatting workflow.
- Format only files changed by the task. Do not reformat unrelated files.
- Be careful with whitespace-sensitive HTML, Liquid, inline scripts/styles, preformatted content, and intentionally spaced text. Formatting must not intentionally rewrite page copy or change rendered behavior.

## Verification and reporting

1. Inspect the target source and relevant call sites or page references.
2. State the exact intended change and obtain approval for that modification.
3. Make the smallest scoped edit.
4. Format modified authored HTML, CSS, and JavaScript with the repository's configured formatter.
5. Inspect the complete diff for accidental copy changes, altered links or metadata, CSS behavior changes, JavaScript logic changes, and unrelated edits.
6. Run the website source-formatting check and `git diff --check`.
7. For behavior, layout, accessibility, or SEO changes, perform appropriate browser/device or targeted verification when available. A formatting check alone does not prove correctness.
8. Report changed files, checks actually performed, results, and anything that could not be tested.

Never claim that formatting proves website behavior, SEO, accessibility, or browser compatibility. Never claim a check passed unless its result was observed.
