# LiveStagix Website

The public-facing product website for **LiveStagix**, the Android live wallpaper experience.

This repository contains a lightweight static website built with HTML, CSS, vanilla JavaScript, and Jekyll/Liquid includes. GitHub Pages publishes the site from the `main` branch.

## Start here (AI agents)

Use this README as the repository entry point. Before inspecting or changing files, read [AGENTS.md](AGENTS.md) for the required working rules and task-based documentation guidance.

Agents should not read every document by default. Follow the routing in `AGENTS.md` and open only the references relevant to the task.

## Documentation

- [Agent instructions](AGENTS.md) — mandatory rules for AI coding agents and automated tools, including which documentation to consult for different tasks.
- [Website structure](docs/STRUCTURE.md) — pages, shared includes, styles, scripts, assets, discovery resources, workflows, and publishing.
- [Implementation status](docs/IMPLEMENTATION.md) — functionality currently present in the website source, external integrations, automation, and known documentation-maintenance observations.
- [Website decisions](docs/DECISIONS.md) — established conventions, constraints, and rationale where it is supported by repository evidence.
- [Website SEO keyword strategy](docs/SEO-KEYWORD-STRATEGY.md) — website-focused adaptation of LiveWP's ASO research, candidate keyword-to-page mapping, evidence requirements, and proposed content discussion. Does not authorize page edits.

These `docs/` references are task-specific. Their presence in this index does not mean agents must read all of them for every task.

## Public website

- **Website:** https://livestagix.devdas74.com/
- **User Guide:** https://livestagix.devdas74.com/user-guide/
- **Google Play listing:** https://play.google.com/store/apps/details?id=com.livewp.app
- **Latest official APK release:** https://github.com/LiveStagix/LiveWP-Releases/releases/latest
- **All APK releases and release notes:** https://github.com/LiveStagix/LiveWP-Releases/releases
- **Privacy Policy:** https://livestagix.devdas74.com/privacy-policy/

## Distribution and maintenance

The website presents Google Play and direct APK installation as separate distribution routes. Official APK assets are published in `LiveStagix/LiveWP-Releases`; this repository does not store duplicate APK files.

Publish official Stable APK assets in the release repository. The one-time 1.84 compatibility release retains the legacy `LiveStagix_beta.apk` filename; from 1.85 onward, use `LiveStagix.apk`. The website reads the published asset name from `release.json` and builds its direct-download URL from that value. Keep historical tags and assets unchanged.

For page organization, release integration, search resources, and workflow behavior, consult [Website Structure](docs/STRUCTURE.md). Inspect the live source and workflow definitions before making changes.

© LiveStagix
