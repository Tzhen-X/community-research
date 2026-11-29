# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-11-30

### Added

- Initial open-source release of the `community-research` Agent Skill following the [Agent Skills](https://agentskills.io) open specification.
- Default-on verification paradigm (burden-of-proof inversion) with 6 objective exemptions.
- Step 0 channel self-check and two-tier depth control: default 30–60s Light Probe (with mandatory falsification query) vs. on-demand Full Research.
- Unified workflow combining Upstream-First Debug (locate before patching, without halting on first failure) and Five-Mode Deep Research (Troubleshooting, Implementation Search, Skill Pre-check, Upstream PR Pre-check, Capability Discovery).
- Six portable reference manuals and a bundled MIT `LICENSE` under `skills/community-research/`.
- Zero-dependency repository validator (`scripts/validate_skill.py`) and unit test suite (`scripts/test_validate_skill.py`) checking Agent Skills frontmatter constraints, Markdown links/anchors, license bundling, and secret-redacted portability hygiene.
