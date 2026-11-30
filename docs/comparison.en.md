# Positioning & Ecosystem Comparison

**English** | [简体中文](comparison.md)

> **Reference date:** Compiled in **2026-11** from each project's public GitHub `README` and repository metadata. This guide compares **architectural focus slices and best-fit scenarios** rather than subjective scores. Open-source projects evolve quickly—if any entry here is outdated or inaccurate, maintainers and users are very welcome to open an Issue or PR to correct it.

When browsing the Agent Skills ecosystem, developers often encounter similarly named tools—"community research," "social media research," "Deep Research," and "up-to-date docs MCPs"—and have to figure out the boundaries themselves. This page lays out how common open-source options fit together so you can quickly decide **what to install, when not to use `community-research`, and how to combine them.**

---

## 1. The Five Layers at a Glance

Open-source tools related to external research for AI coding agents generally fall into five distinct layers:

| Layer / Strategy Slice | Primary Problem Solved | Trigger Model | Typical Latency & Output | Representative Projects |
| --- | --- | --- | --- | --- |
| **1. Docs & Retrieval Channels** | Supply fresh external data into context (versioned API docs, web scraping, search indices) | Tool call / MCP / CLI | Seconds; raw doc snippets or search results | [`upstash/context7`](https://github.com/upstash/context7), Tavily / Exa / Firecrawl / `gh` CLI |
| **2. Social-Signal & Trend Skills** | Track what real people are discussing right now across Reddit, X, YouTube, HN, TikTok, etc. | Explicitly invoked by user | Minutes; engagement-weighted trend briefs, comment mining, outlier analysis | [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill), [`ScrapeCreators/social-media-research-skills`](https://github.com/ScrapeCreators/social-media-research-skills) |
| **3. Long-Form Deep Research** | Break down broad/complex topics into sub-questions, dispatch parallel subagents, and deliver structured cited reports | Explicitly invoked by user | 2–45 minutes; multi-phase pipeline + long-form report | [`Weizhena/Deep-Research-skills`](https://github.com/Weizhena/Deep-Research-skills), [`199-biotechnologies/claude-deep-research-skill`](https://github.com/199-biotechnologies/claude-deep-research-skill), [`wshuyi/deep-research`](https://github.com/wshuyi/deep-research), [`bytedance/deer-flow`](https://github.com/bytedance/deer-flow) |
| **4. Academic & Domain Research Suites** | Literature reviews, hypothesis design, citation verification, and specialized AI/ML experiment workflows | Loaded per research sub-task | Varies; collections of dozens to hundreds of domain skills | [`Orchestra-Research/AI-Research-SKILLs`](https://github.com/Orchestra-Research/AI-Research-SKILLs), [`KalarisLabs/research-agent-skills`](https://github.com/KalarisLabs/research-agent-skills) |
| **5. Always-On Verification & Debug Guardrail (This Repo)** | Stop coding agents from guessing external facts from stale priors during everyday coding, tool selection, and debugging | **Default-on** (burden-of-proof inversion; 6 objective exemptions) | **Default 30–60s Light Probe** (with mandatory falsification), escalating on demand to Five-Mode Deep Research or Upstream Debug | [`Tzhen-X/community-research`](../README.en.md) |

---

## 2. Comparison with Similarly Named & Companion Community Projects

These projects are most often compared with `community-research` because their names or goals look close on the surface, yet each owns a distinct slice:

### 1. [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) (MIT)

- **Where it shines:** Positioned as *"an AI agent-led search engine scored by upvotes, likes, and real money—not editors."* It researches any topic over the past 30 days across Reddit, X, YouTube, Hacker News, Polymarket, GitHub, and the web, synthesizing engagement-weighted community sentiment. Supports `npx skills add` and Claude Code marketplace installation.
- **Key difference:**
  - `last30days-skill` answers **"What has the community been talking about over the last 30 days, and what signals are trending?"**—an explicitly invoked social/trend radar.
  - `community-research` answers **"Before I write this code, fix this error, or pick this library, are my external assumptions still true, did upstream already fix it, and what counter-examples/pitfalls exist?"**—an always-on engineering verification guardrail with zero external scraper dependencies (pure skill rules riding on whatever search/`gh`/browser tools your host already has).
- **How to choose:** Install `last30days-skill` when you want a 30-day multi-platform community pulse. Install `community-research` when you want your coding agent to stop guessing API versions, release states, or upstream bug roots during daily engineering.

### 2. [`ScrapeCreators/social-media-research-skills`](https://github.com/ScrapeCreators/social-media-research-skills) (MIT, requires ScrapeCreators API key)

- **Where it shines:** A suite of 10 specialized social-media research skills (`outlier-post-finder`, `comment-mining`, `transcript-intelligence`, `competitor-social-research`, `ad-library-teardown`, `trend-discovery`, etc.) spanning TikTok, Instagram, YouTube, Reddit, X, and LinkedIn, powered by the ScrapeCreators API.
- **Key difference:** Purpose-built for **content marketing, creator research, ad analysis, and audience demand discovery**, backed by a dedicated social-data API. `community-research` targets **software engineering verification and upstream troubleshooting**, with no paid data-provider lock-in.

### 3. [`upstash/context7`](https://github.com/upstash/context7) (MIT)

- **Where it shines:** Pulls up-to-date, version-specific official library documentation and code examples directly into your coding agent's context via MCP or `ctx7` CLI + Skill, cutting down hallucinated APIs.
- **Key difference:** `context7` is a **data retrieval channel** solving *"give me fresh official docs."* `community-research` is a **behavioral & methodology layer** solving *"when must the agent verify, how to force a falsification query (since official docs rarely highlight unpatched regressions or real-world caveats), and how to trace upstream issues/releases when debugging."* They stack cleanly together.

---

## 3. Strategy-Slice Comparison with Deep Research & Academic Suites

Even among tools focused on web research, Deep Research skills and `community-research` optimize for very different cadences and outputs:

| Dimension | Deep Research Skills / Harnesses | `community-research` (This Repo) |
| --- | --- | --- |
| **Representative projects** | [`Weizhena/Deep-Research-skills`](https://github.com/Weizhena/Deep-Research-skills) (two-phase outline + parallel subagents), [`199-biotechnologies/claude-deep-research-skill`](https://github.com/199-biotechnologies/claude-deep-research-skill) (3–8+ phase tiered modes, 2–45 min), [`wshuyi/deep-research`](https://github.com/wshuyi/deep-research) (8-step methodology + L1–L4 tiers + independent verification agent), [`bytedance/deer-flow`](https://github.com/bytedance/deer-flow) (long-horizon SuperAgent harness) | [`Tzhen-X/community-research`](../README.en.md) (portable Markdown-only Agent Skill with zero extra runtime or Python dependencies) |
| **Trigger strategy** | **Explicitly invoked:** User kicks off a dedicated research session on a topic | **Default-on (burden-of-proof inversion):** Verifies any external fact by default unless one of 6 objective exemptions applies |
| **Latency & cost profile** | Optimized for **high-depth standalone investigations** (typically minutes to tens of minutes) | **Two-tier depth:** 30–60s Light Probe by default so everyday coding stays fast; escalates to Full Research only for selection, architecture, skill design, PR pre-checks, or contradictions |
| **Primary output** | Deliverable long-form structured reports with full citations and sections | **Minimum sufficient evidence to guide the next engineering action** (exact version/commit, upstream status, pitfalls, `Adopt`/`Adapt`/`Build` verdict) |
| **Debugging bridge** | Usually scoped to topic research rather than local error triage or upstream issue tracking | Unifies **Upstream-First Debug** and **Five-Mode Deep Research** in one entry point (`Closed ≠ Fixed`, `Merged ≠ Released`, `Unit tests pass ≠ Works locally`), without halting on every first failure |
| **Counter-evidence check** | Several projects offer credibility scoring or a post-draft verification agent (e.g., `wshuyi/deep-research`, `199-biotechnologies`) | **Up-front mandatory falsification:** Even a 30-second light probe checking a version number must include at least 1 query targeting regressions, recalls, pitfalls, or independent counter-examples |
| **Academic / ML suites** | Suites like [`Orchestra-Research/AI-Research-SKILLs`](https://github.com/Orchestra-Research/AI-Research-SKILLs) and [`KalarisLabs/research-agent-skills`](https://github.com/KalarisLabs/research-agent-skills) specialize in literature reviews, ML training/eval, and scientific papers | Scoped to general software-engineering verification, troubleshooting, and implementation triage rather than academic paper pipelines |

---

## 4. When NOT to Use `community-research`

Knowing where a tool ends saves evaluation time:

1. **You want a comprehensive, publication-grade multi-page report on a broad topic:** Use a dedicated Deep Research skill (`Weizhena/Deep-Research-skills`, `199-biotechnologies/claude-deep-research-skill`, `wshuyi/deep-research`, `bytedance/deer-flow`) or a model provider's native Deep Research mode.
2. **You want 30-day social buzz, viral post discovery, comment mining, or ad teardowns:** Use `mvanhorn/last30days-skill` or `ScrapeCreators/social-media-research-skills`.
3. **You need a fresh documentation/search backend itself:** `community-research` does not ship its own crawler or search index—pair it with `upstash/context7`, a search MCP, or your host's built-in WebSearch and `gh` CLI.
4. **You are running academic literature reviews, scientific experiment design, or ML training pipelines:** Domain-specific suites (`KalarisLabs/research-agent-skills`, `Orchestra-Research/AI-Research-SKILLs`) fit better.

---

## 5. Recommended Combinations

Because these projects operate on complementary layers, they work well side by side:

- **Everyday coding baseline:** `community-research` (always-on verification guardrail + 30–60s falsification probe + upstream-first debug) + `upstash/context7` (fresh official library docs) + `gh` CLI (direct release/issue lookup).
- **Heavy standalone investigation (on demand):** Explicitly invoke a Deep Research skill (such as `Weizhena/Deep-Research-skills` or `wshuyi/deep-research`) when you want a full multi-page report.
- **Recent social sentiment & topic radar (on demand):** Explicitly invoke `mvanhorn/last30days-skill` when you want to see what communities have been saying over the past 30 days.

In short: **channel tools fetch raw sources, Deep Research skills write comprehensive reports, social-signal skills track recent community buzz, and `community-research` keeps your coding agent from guessing external facts during everyday engineering.**

---

## Corrections & Updates

If you maintain or regularly use any project mentioned above and notice that its scope, license, dependencies, or capabilities have changed, please open an [Issue](https://github.com/Tzhen-X/community-research/issues) or Pull Request so we can keep this guide accurate.
