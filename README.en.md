# Community Research

**English** | [简体中文](README.md)

> **Stop letting coding agents guess external facts: default-on verification + mandatory falsification + upstream-first debugging + five-mode deep research.**

An open-source AI Coding Agent skill following the [Agent Skills](https://agentskills.io) specification. Works with Claude Code, Codex, Cursor, Antigravity, Gemini CLI, and any agent supporting `SKILL.md`.

> **Note on skill language:** The core `SKILL.md` and `references/` manuals are currently authored in Simplified Chinese to preserve the precision of the battle-tested rules. Contributions for English skill translations are welcome.

## Why This Skill Exists

The most expensive mistakes made by AI coding agents rarely come from syntax errors—they come from **guessing external facts from stale training priors**:

- Writing code against outdated model capabilities, pricing, API fields, or package versions;
- Repeatedly patching around a third-party bug locally without checking upstream releases or closed issues;
- Evaluating tools purely from vendor landing pages or GitHub star counts without searching for regressions or independent critiques;
- Splitting troubleshooting and architecture research into separate skills, leaving a blind spot in the middle where neither triggers.

`community-research` unifies **Upstream-First Debugging** and **Five-Mode Deep Research** behind a single entry point built on **burden-of-proof inversion**: for any external fact beyond local workspace files, verify first by default unless one of 6 objective exemptions applies.

## Key Mechanisms

1. **Default-On Verification + 6 Objective Exemptions**
   - Bans skipping verification based on "the model already knows" or "a single local trial worked."
   - Skipping is allowed only for 6 objective cases: pure local workspace facts, pure text/formatting edits, primary external source already verified in the current session with unchanged conditions, mechanical execution of an already-approved plan, explicit user offline request, or emergency mitigation.
2. **Step 0: Channel Self-Check**
   - Quickly inventories available tools (built-in WebSearch/WebFetch, `gh` CLI, browser/reader tools, local memory) before searching, and honestly reports gaps rather than fabricating answers when a channel is missing.
3. **Two-Tier Depth Control**
   - **Light Probe (default, ~30–60s):** 2–4 parallel queries (including **at least 1 falsification query**) plus 1–2 primary sources. Stop as soon as the question is answered.
   - **Full Research (on demand):** Escalates automatically for tool/architecture selection, creating or substantially modifying skills, upstream PR pre-checks, open-ended capability discovery, suspected component bugs, or contradictions found during the light probe.
4. **Mandatory Falsification Query**
   - Every light probe and deep research pass must include at least one query targeting pitfalls, limitations, regressions, version recalls, or independent counter-examples—even for simple version checks.
5. **Upstream-First Debug Without Paralysis**
   - Locate actual runtime paths/versions and rule out argument/transient errors first. Clearly scoped call errors can be fixed immediately without stalling on first failure, while full upstream verification triggers before patching third-party source/dependencies/config (without exempting the default light probe).
   - Enforces strict evidence boundaries: `Closed ≠ Fixed`, `Merged ≠ Released`, `Unit tests pass ≠ Works locally`.
6. **Five Deep Research Modes + Two-Gate Requirement Filtering**
   - Covers Troubleshooting, Implementation Search, Skill Pre-check (`Adopt` / `Adapt` / `Build`), Upstream PR Pre-check, and Open-Ended Capability Discovery.
   - Prevents rejecting every open-source candidate over bespoke requirements: a custom requirement acts as a hard filter gate only when (a) candidates genuinely differ on it and (b) building it yourself is genuinely expensive.

## Installation

### Via `skills` CLI (Recommended)

```bash
npx skills add Tzhen-X/community-research
```

Target a specific agent if desired:

```bash
npx skills add Tzhen-X/community-research -a claude-code
npx skills add Tzhen-X/community-research -a codex
npx skills add Tzhen-X/community-research -a cursor
```

### Manual Installation

Copy the `skills/community-research/` directory into your agent's skills folder:

```bash
git clone https://github.com/Tzhen-X/community-research.git
mkdir -p ~/.agents/skills
cp -R community-research/skills/community-research ~/.agents/skills/
```

## Repository Structure

```text
.
├── LICENSE
├── README.md
├── README.en.md
├── CHANGELOG.md
├── scripts/
│   ├── validate_skill.py              # Zero-dependency skill & hygiene validator
│   └── test_validate_skill.py         # Unit tests for the validator
└── skills/
    └── community-research/            # Portable skill bundle installed intact by npx skills add
        ├── LICENSE                    # Bundled MIT license distributed with the skill
        ├── SKILL.md                   # Core rules (default-on, 6 exemptions, two-tier depth)
        └── references/
            ├── upstream-first-debug.md
            ├── five-modes.md
            ├── proactive-triggers.md
            ├── completeness-and-failure.md
            ├── similar-product-review.md
            └── platform-routes.md
```

> Placing the skill under `skills/community-research/` rather than the repository root ensures `npx skills add` installs `SKILL.md`, its bundled `LICENSE`, and the entire `references/` directory intact.

## Validation

Run the built-in validator and unit tests (Python 3 standard library only):

```bash
python3 scripts/validate_skill.py
python3 -m unittest scripts/test_validate_skill.py
```

## License

[MIT](LICENSE)
