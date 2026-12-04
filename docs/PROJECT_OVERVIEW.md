# V500 — Vault 500

## Product identity

- Product name: **V500**
- English expansion: **Vault 500**
- Product type: cross-platform Obsidian plugin ecosystem manager
- Primary repository: https://github.com/luckyjin888/V500
- Product authority: this repository is the single source of truth for product capabilities and direction.

V500 is an independent community project. It is not affiliated with, endorsed by, or an official product of Obsidian or S&P Dow Jones Indices.

## Product mission

Help users discover, understand, evaluate, compare, install, configure, update, and maintain existing Obsidian community plugins. Prefer mature open-source projects and existing APIs over rebuilding functionality. Do not rewrite third-party plugins or change their original behavior without an explicit, justified need.

## Two runtime forms, one product

1. **Desktop application** — the standalone application, currently centered on the Python desktop manager.
2. **Obsidian runtime adapter** — the TypeScript adapter in `mobile-plugin/`, packaged for the Obsidian Community Directory.

These are two delivery forms of one product, not separate products with independent feature roadmaps. Keep shared models, catalogue data, and reusable business logic aligned. Keep platform-specific dependencies, build pipelines, and tests isolated where required.

## Product capability roadmap

The following is the product direction; it must not be mistaken for a claim that every capability is already implemented.

- **Plugin catalogue:** discovery, search, categories, tags, filters, recommendations, official directory metadata, and detailed plugin profiles.
- **Reviews and reputation:** ratings, comments, pros/cons, version-specific feedback, rating distributions, reporting, spam prevention, and moderation. User satisfaction must remain separate from maintenance activity.
- **Plugin intelligence:** author, plugin ID, source repository, releases, dependencies, use cases, and platform support.
- **Comparison:** identify similar plugins, compare capabilities and trade-offs, and explain suitable use cases.
- **Installation and management:** single and batch installation, enable/disable, uninstall, configuration backup/restore, conflict checks, and dependency checks, subject to each runtime's actual API capabilities.
- **Compatibility:** plugin and Obsidian versions, desktop/mobile support, update notices, and end-of-maintenance warnings.
- **Maintenance monitoring:** repository activity, releases, issues, pull requests, archived status, and maintenance signals. Activity is not a proxy for user satisfaction.
- **Security and risk:** declared permissions/capabilities, network behavior, known issues, dependency risk, automated scan findings, and human review. Automated results, human audits, and user reviews must be displayed separately.
- **Multi-platform:** macOS, Windows, iOS/iPadOS, and Android, with explicit evidence for each platform.

## Architecture principles

The long-term architecture is organized around reusable layers:

1. Core — shared business rules and data models.
2. Plugin Catalog — plugin directory and profiles.
3. Reviews — ratings and feedback.
4. Compatibility — version and platform evidence.
5. Maintenance — repository and release health.
6. Security — risk signals and audit records.
7. Adapters — runtime-specific integration.
8. Desktop/Application — standalone application entry points.

Do not reorganize the repository or perform broad rewrites merely to make the directory structure look cleaner. Inspect existing code and tests first, then migrate incrementally.

## Obsidian adapter constraints

- Use supported Obsidian APIs; do not assume Node.js/Electron APIs are available on mobile.
- Do not assume an Obsidian plugin can manage other Vaults.
- Do not modify arbitrary third-party plugin settings or private configuration files.
- Only modify allowlisted files in the current Vault after clear user confirmation.
- Where the Obsidian API cannot provide a capability, document the limitation rather than pretending it is supported.
- Any new generic capability should be designed in V500's shared product/core layer first, then evaluated for adapter support.

## Privacy and security

- Do not upload Vault note contents.
- Do not collect API keys, cookies, or private configuration.
- Collect only the minimum data needed for the feature.
- Explain user consent and data use.
- Keep review data separate from automated security findings.
- Document scoring and moderation rules transparently.

## Development and release workflow

1. Inspect the current repository, history, and relevant pull requests.
2. Research mature open-source alternatives and existing APIs.
3. Review licenses, maintenance, API constraints, and platform support.
4. Define an implementation plan and acceptance criteria.
5. Work on a dedicated feature branch and pull request.
6. Run automated tests and required manual tests.
7. Complete security and platform compatibility review.
8. Submit a pull request for review.
9. Merge and release only after explicit maintainer approval.

Do not directly change `main`, merge pull requests, publish formal releases, or submit to the Community Directory without explicit authorization.

## Feature status

This document describes product identity, principles, and roadmap. Implemented features and release blockers must be tracked in code, tests, and the current release-readiness document. Never advertise roadmap items as shipped.
