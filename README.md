# LiveStagix Website

The public-facing product website for **LiveStagix**, the Android live wallpaper experience.

This repository contains a lightweight static website built with HTML, CSS, vanilla JavaScript, and Jekyll/Liquid includes. GitHub Pages publishes the site from the `main` branch.

## Documentation

Start here, then use the document that matches the work:

- [Website structure](docs/STRUCTURE.md) — pages, shared includes, styles, scripts, assets, discovery resources, workflows, and publishing.
- [Implementation status](docs/IMPLEMENTATION.md) — functionality currently present in the website source, external integrations, automation, and known documentation-maintenance observations.
- [Website decisions](docs/DECISIONS.md) — established conventions, constraints, and rationale where it is supported by repository evidence.
- [Agent instructions](AGENTS.md) — rules for AI coding agents and automated tools. This file is agent guidance, not website documentation.

## Public website

- **Website:** https://livestagix.github.io/
- **User Guide:** https://livestagix.github.io/user-guide/
- **Google Play listing:** https://play.google.com/store/apps/details?id=com.livewp.app
- **Latest official APK release:** https://github.com/LiveStagix/LiveWP-Releases/releases/latest
- **All APK releases and release notes:** https://github.com/LiveStagix/LiveWP-Releases/releases
- **Privacy Policy:** https://livestagix.github.io/privacy-policy/

## Distribution and maintenance

The website presents Google Play and direct APK installation as separate distribution routes. Official APK assets are published in `LiveStagix/LiveWP-Releases`; this repository does not store duplicate APK files.

Publish official Stable APK assets in the release repository. The one-time 1.84 compatibility release retains the legacy `LiveStagix_beta.apk` filename; from 1.85 onward, use `LiveStagix.apk`. The website reads the published asset name from `release.json` and builds its direct-download URL from that value. Keep historical tags and assets unchanged.

For page organization, release integration, search resources, and workflow behavior, consult [Website Structure](docs/STRUCTURE.md). Inspect the live source and workflow definitions before making changes.

© LiveStagix
