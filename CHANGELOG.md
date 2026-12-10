# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed
- Squad sprites rebuilt for consistency: every awake sprite now shares the same body and pixel-identical goggles, and all sleeping sprites share one sitting body with the same switched-off goggles.
- Work animations redrawn with a still body: the architect thinks, performance pumps a fist, interaction presses holographic buttons and the builder stacks holographic blocks by hand.
- The architect no longer holds a blueprint; its brain is centred over the goggles.
- The reviewer's magnifier is now a holographic ring that shows the magnified eye, with a scan line and a check mark. Holographic items drop the dark outline and shimmer with scanlines.
- The builder no longer carries a hammer; the hard hat identifies it.

## [0.1.0] - 2026-12-10

### Added
- `alex-squad` plugin marketplace.
- `squad-unity-xr` plugin with five agents: xr-architect, xr-reviewer, xr-performance, xr-interaction and xr-builder.
- Skills: unity-senior-playbook, unity-xr-project-rules and unity-xr-terminal.
- Squad mascot sprites (awake, asleep, work and sleep animations) with `assets/squad/manifest.json`.
- Testing method in `docs/TESTING.md`.
