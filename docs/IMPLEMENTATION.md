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

## 8. Planned work

No future feature is classified as approved or scheduled by this document. Add planned work only when it has been explicitly agreed. Keep planned items separate from implemented functionality and update this document when implementation is verified.
