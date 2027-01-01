<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg?v=7" />
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg?v=7" />
    <img src="assets/banner.svg?v=7" alt="Caliper: engineering skills for AI coding agents. Measure twice. Ship once. Design, backend and security." width="100%" />
  </picture>
</p>

<h1 align="center">Caliper Agent Skills</h1>

<p align="center">
  <strong>Design (WCAG 2.2, HIG, motion) · Backend (APIs, DB, migrations) · Security (OWASP 2025, pre-push, Ship Gate)</strong>
</p>

<p align="center">
  <a href="https://github.com/monaalpatel/caliper/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/monaalpatel/caliper/ci.yml?branch=main&style=flat-square&label=CI&color=0D6E67" alt="CI" /></a>
  <a href="https://github.com/monaalpatel/caliper/releases/latest"><img src="https://img.shields.io/github/v/release/monaalpatel/caliper?style=flat-square&color=1E293B" alt="Latest release" /></a>
  <a href="https://marketplace.visualstudio.com/items?itemName=monaalpatel.caliper"><img src="https://img.shields.io/badge/VS%20Code%20Marketplace-monaalpatel.caliper-007ACC?style=flat-square&labelColor=1E293B" alt="VS Code Marketplace" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1E293B?style=flat-square" alt="MIT License" /></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/spec-Agent%20Skills-38BDF8?style=flat-square&labelColor=1E293B" alt="Agent Skills Spec" /></a>
  <img src="https://img.shields.io/badge/deps-0-1E293B?style=flat-square" alt="Zero Dependencies" />
</p>

<p align="center">
  <a href="https://monaalpatel.github.io/caliper/">Caliper website</a> ·
  <a href="#why-caliper">Why</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start-clean-caliper-layout">Quick Start</a> ·
  <a href="#modules">Modules</a> ·
  <a href="#reinforcement-loop">Reinforcement Loop</a> ·
  <a href="#mcp-integration">MCP</a> ·
  <a href="#cli-checkers">CLI</a> ·
  <a href="#updates--notifications">Updates</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

---

**Caliper Agent Skills** is an open-source engineering plugin for AI coding agents, with skills for **design, backend, and security**. Caliper uses the [Agent Skills format](https://agentskills.io/) and works with compatible tools including Claude Code, Cursor, OpenAI Codex, GitHub Copilot, OpenCode, Devin AI, and Antigravity.

Instead of dumping 60+ overlapping skill folders into every repository, Caliper ships three compact, conflict-free routers (**`caliper-design`**, **`caliper-backend`**, and **`caliper-security`**, **19 focused modules / 22 skills total**), zero-dependency Python CLI checkers (plus an optional `check_ui.py` detector wrapper), CI validation, and continuous `.caliper/` reinforcement loops.

<p align="center">
  <img src="assets/logo.svg?v=2" alt="Caliper emblem — Design caliper beam, Security shield cavity, Backend modular stack" width="64" height="64" />
  <br />
  <sub><strong>Design</strong> (calibrated caliper beam) &nbsp;·&nbsp; <strong>Security</strong> (negative-space shield) &nbsp;·&nbsp; <strong>Backend</strong> (3-layer modular stack)</sub>
</p>

---

## Why Caliper

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/why-caliper-dark.svg?v=1" />
    <source media="(prefers-color-scheme: light)" srcset="assets/why-caliper.svg?v=2" />
    <img src="assets/why-caliper.svg?v=2" alt="Why Caliper: overlapping skill files replaced by three routers for design, backend and security, with a read, build, verify, learn loop." width="100%" />
  </picture>
</p>

| Typical Skill Pile | Caliper |
| :--- | :--- |
| 30–60 overlapping folders (`~8 MB`, 100k+ words) | **3 routers + 19 focused modules (zero-dependency)** |
| Conflicting styling, backend, and security advice | **Single coherent engineering standard** |
| Mistakes repeated on every new chat | **`.caliper/` Learned Rules writeback loop** |
| Eyeballed contrast, targets, push & security checks | **`check_hig.py`, `check_security.py`, `check_prepush.py`, `check_release_evidence.py` & workflow evidence tools** |
| Broken links, BOMs, and silent truncation | **GitHub Actions validating every PR (Python 3.11 & 3.12)** |

### Context & Token Budget

Measured from the repository (`~4 chars/token` estimate; `skills/**/*.md` totals 42 files / 29,010 words / `~52.4k` tokens, never loaded all at once):

| Load Layer | Words | Est. Tokens |
| :--- | ---: | ---: |
| Always-on invariants (`rules/AGENTS.md`) | 770 | `~1.5k` |
| Router only — `caliper-design` / `caliper-security` / `caliper-backend` | 329 / 353 / 760 | `~0.8k` / `~0.8k` / `~1.5k` |
| Typical task (router + 1 avg module) — Design | ~1,399 | `~2.7k` |
| Typical task (router + 1 avg module) — Backend | ~1,835 | `~3.4k` |
| Typical task (router + 1 avg module) — Security | ~1,139 | `~2.3k` |

---

## Install

### One-Command Cross-Agent Install *(Claude Code · Cursor · Codex · Copilot · OpenCode)*

Works on **macOS, Linux, and Windows** via the open Agent Skills CLI:

```bash
# Global (all projects)
npx skills add monaalpatel/caliper --global

# Single project
npx skills add monaalpatel/caliper

# Or with GitHub CLI
gh skill install monaalpatel/caliper
```

### One-Command Antigravity Global Plugin *(All OSes)*

<details open>
<summary><strong>macOS / Linux</strong></summary>

```bash
curl -fsSL https://raw.githubusercontent.com/monaalpatel/caliper/main/scripts/install.sh | sh
```

Symlinks `~/tools/caliper` into `~/.gemini/config/plugins/caliper`. Re-run the same command anytime to update, then enable **Caliper** in **Customizations → Plugins**.

</details>

<details>
<summary><strong>Windows (PowerShell)</strong></summary>

```powershell
irm https://raw.githubusercontent.com/monaalpatel/caliper/main/scripts/install.ps1 | iex
```

Clones into `$HOME\tools\caliper` and copies into `$HOME\.gemini\config\plugins\caliper`. Re-run anytime to update, then enable **Caliper** in **Customizations → Plugins**.

</details>

<details>
<summary><strong>Manual / Single Repository</strong></summary>

```bash
# Antigravity project plugin
git clone https://github.com/monaalpatel/caliper.git .agents/plugins/caliper

# Or copy only the skill pack into any Agent Skills folder
# (Install all 3 routers together: caliper-design has 1 link and caliper-security has 9 links to sibling pillars; only caliper-backend has 0.)
git clone --depth 1 https://github.com/monaalpatel/caliper.git /tmp/caliper
mkdir -p .agents/skills && cp -r /tmp/caliper/skills/* .agents/skills/
```

</details>

---

## Quick Start (Clean `.caliper/` Layout)

Keep your project root clean — Caliper stores all evolving memory and feature specs inside a single `.caliper/` folder (just like `.github/` or `.vscode/`):

```text
your-project/
└── .caliper/
    ├── DESIGN.md              # Visual tokens, archetype & Learned Design Rules
    ├── RUNBOOK.md             # Backend memory & Learned Engineering Rules
    ├── SECURITY.md            # Threat model, trust boundaries & Learned Security Rules
    └── specs/                 # Per-feature contracts (e.g., billing-refunds.md)
```

1. **Initialize `.caliper/`** in your project (ships inside `caliper-design/` so `npx skills add` users have it too — creates `.caliper/specs/` and never overwrites existing files):
   ```bash
   python3 path/to/skills/caliper-design/init.py .
   # Preview first without writing files:
   python3 path/to/skills/caliper-design/init.py . --dry-run
   ```
   *(If you installed via `npx skills add`, `path/to/skills` is typically `~/.agents/skills` or `.agents/skills`; via Antigravity `install.sh` / `install.ps1`, it is `~/tools/caliper/skills`. Existing projects using root `DESIGN.md` or `RUNBOOK.md` continue to work automatically as fallbacks.)*
2. **Set your direction in 6 short lines** inside `.caliper/DESIGN.md` (archetype from [`inspiration.md`](skills/caliper-design/caliper-craft/inspiration.md), character, world, moments, signature, single accent).
3. **Prompt your agent** using one of the recipes below. It reads `.caliper/`, loads only the narrow module needed, verifies contrast/tests, and writes recurring lessons back.

### Prompt Recipes

| Goal | Copy-Paste Prompt | Modules |
| :--- | :--- | :--- |
| **Build a screen** | `Use caliper-design to build the billing view following DESIGN.md.` | `craft` → `copy` → `systems` |
| **Remove AI slop** | `Run caliper-craft on this page and fix spacing, neutrals, type, and icons.` | `craft` + `copy` |
| **Tune or cut motion** | `Use caliper-motion to refine this modal and sidebar. Cut unnecessary motion.` | `motion` |
| **Tighten UX copy** | `Run a quantified caliper-copy audit on src/pages/ as Before -> After.` | `copy` |
| **Ship-readiness audit** | `Audit this view with caliper-audit: check_hig.py, worst-case data, CLS, mobile.` | `audit` |
| **Rams critique** | `Score this UI against Dieter Rams (0-3 each) with a NEW/REFINE/REDESIGN verdict.` | `audit` |
| **Complex React UI** | `Design this searchable data grid and form with caliper-systems and Mantine MCP.` | `systems` |
| **Explore options** | `Use caliper-prototype to build 3 distinct layouts behind a dev-only switcher.` | `prototype` |
| **Plan API / migration** | `Write a compact spec for this endpoint and migration using caliper-spec.` | `spec` → `data` + `api` |
| **Implement lean fix** | `Fix the root cause across all callers with caliper-runtime and verify it.` | `runtime` → `verify` |
| **Review PR / repo** | `Run caliper-review on the last commit — bugs, scale, missing tests, bloat.` | `review` |
| **Check blast radius** | `Run caliper-review on this diff. Identify the critical safety assumption and test it through the real entry point.` | `review` → `verify` |
| **Map a lifecycle** | `Draw the save and retry statechart, including the commit and acknowledgement boundaries.` | `spec` |
| **Check an invariant** | `Model-check whether a retry can create a duplicate, then replay any counterexample.` | `verify` → `spec` for a chart |
| **Security review** | `Review this change with caliper-secure-code and caliper-crypto for OWASP & Rust traps.` | `secure-code` + `crypto` |
| **Threat model** | `Run STRIDE threat modeling with caliper-threat and update .caliper/SECURITY.md.` | `threat` |
| **Pre-push guard** | `Run caliper-overwatch with check_prepush.py before pushing or opening a PR.` | `overwatch` |
| **Pre-prod Ship Gate** | `Run caliper-preprod with check_security.py before deploying this repo.` | `preprod` |

For repeatable release reviews, use the [release review recipe](skills/caliper-security/caliper-preprod/recipes/RELEASE-REVIEW.md). It evaluates a release evidence ledger locally and includes an optional Goose adapter for structured summaries.

Three companion tools turn review observations into repeatable checks:

| Check | What it reports |
| :--- | :--- |
| [Compare interaction snapshots](skills/caliper-design/caliper-craft/refinement.md#compare-behavior-snapshots) | Changed, preserved and unverified results for form, navigation and keyboard checks on the same UI journey. |
| [Check a dependency impact trace](skills/caliper-backend/caliper-spec/references/codebase-mapping.md#check-the-trace-before-reporting) | Index freshness, source citations, and the weakest link in each deployment path. |
| [Inventory a release ZIP](skills/caliper-security/caliper-hardening/SKILL.md#3-defensive-anti-re--counter-rea-packaging-owned-builds-only) | The artifact's digest, member names, possible debug files and nested coverage gaps, without unpacking the archive. |

---

## Modules

### `caliper-design` — Design Engineering

All design modules live inside [`skills/caliper-design/`](skills/caliper-design/) behind one lightweight router so your agent reads only what the task requires.

| Module | What It Enforces |
| :--- | :--- |
| **[`caliper-craft`](skills/caliper-design/caliper-craft/SKILL.md)** | Direction setting, 4px grid, quiet tinted neutrals, 3 text roles, chrome-only Liquid Glass (+ reduced-transparency fallback), optical typography, imagery & art direction, RTL logical properties, anti-slop ban list, and **7 AA-verified aesthetic archetypes** in [`inspiration.md`](skills/caliper-design/caliper-craft/inspiration.md). |
| **[`caliper-motion`](skills/caliper-design/caliper-motion/SKILL.md)** | Usage-frequency gate (zero animation on 100+/day keyboard actions), compositor-only properties (`transform`, `opacity`), damped springs, 30%/70% live interruption/reversal checks, `pointer-events: none` on closing overlays, velocity handoff, 1:1 gestures, and frame-budget diagnostics. |
| **[`caliper-copy`](skills/caliper-design/caliper-copy/SKILL.md)** | Product voice chart & glossary (`templates/DESIGN.md`), 4-pass editing order (`purposeful → concise → conversational → clear`), tone by situation, accessibility & localization expansion checks, mutation-state (`pending`/`durable`/`uncertain`) copy, and live hook/token guardrails (`placeholder=" "`, `{tokens}`). |
| **[`caliper-audit`](skills/caliper-design/caliper-audit/SKILL.md)** | Platform-specific Apple HIG (6 target profiles + web `44×44` CSS px), 5-lens severity order, WCAG 2.2 A/AA (incl. optional Playwright + axe state scans), `Mis-tap`/`Jump`/`Jitter` CLS audits, worst-case data stress testing, 5-signal design-correction loop, Dieter Rams 0–3 critique, and [`check_hig.py`](skills/caliper-design/caliper-audit/check_hig.py). |
| **[`caliper-systems`](skills/caliper-design/caliper-systems/SKILL.md)** | Stack-agnostic component architecture (React, Vue, Svelte, Angular, Web Components, native `<dialog>`/`popover`/CSS `@layer`), Mantine MCP reference workflow, `project > global > defaults` token precedence, explicit `z-index` ladder (`1` → `1200`), forms, comboboxes, virtualized grids, calendars, toasts, and RTL testing. |
| **[`caliper-prototype`](skills/caliper-design/caliper-prototype/SKILL.md)** | Pre-build UI research, 2–3 genuinely distinct live variants behind a dev-only switcher, plus optional React Native/Expo and Swift 6 platform rules. |

### `caliper-backend` — Backend Engineering

All backend modules live inside [`skills/caliper-backend/`](skills/caliper-backend/) behind one lightweight router (with starter [`templates/SPEC.md`](skills/caliper-backend/templates/SPEC.md)).

| Module | What It Enforces |
| :--- | :--- |
| **[`caliper-spec`](skills/caliper-backend/caliper-spec/SKILL.md)** | Grounded codebase mapping (`[KNOWN]`/`[INFERRED]`/`[UNKNOWN]`), adaptive planning (`direct`/`compact`/`deep`/`replan`), data/API contracts, failure matrix, and Definition of Done. |
| **[`caliper-api`](skills/caliper-backend/caliper-api/SKILL.md)** | Stack-agnostic HTTP/REST, GraphQL, gRPC/RPC design (Node/TS, Python, Go, Rust, C/C++, Java), strict boundary validation, API compatibility checks, `409` vs `412` preconditions (RFC 9110), scoped partial updates, UTF-8 byte batching, per-route body budgets, RFC 9457 / structured errors, W3C `traceparent` correlation, and cancellation/graceful shutdown. |
| **[`caliper-data`](skills/caliper-backend/caliper-data/SKILL.md)** | SQL/NoSQL/cache reliability (PostgreSQL, MySQL/InnoDB, SQLite, MongoDB, Redis), stable snapshot isolation, durable commits & single-file replacement crash boundaries, soft-delete lifecycles, rolling `Expand → Backfill → Cut over → Contract` migrations, composite indexes, and N+1 / `EXPLAIN` discipline. |
| **[`caliper-runtime`](skills/caliper-backend/caliper-runtime/SKILL.md)** | Smallest complete diff (YAGNI ladder), subtract-before-you-add, build-the-lever, `shortcut:` limit comments, durable scoped idempotency keys, delayed-AI publication/delivery/grounding guards, bounded retries/timeouts, non-blocking async safety, and UTC/Decimal rules. |
| **[`caliper-verify`](skills/caliper-backend/caliper-verify/SKILL.md)** | Evidence hierarchy, two-edit behavioral tests, boundary/migration & delayed-AI tests, project verification guides (`templates/VERIFICATION.md`), formal verification workflow, reproducible benchmark checks (≥5 alternating runs), SkillsBench-style skill evaluation, and optional MCP Inspector contract checks. |
| **[`caliper-review`](skills/caliper-backend/caliper-review/SKILL.md)** | PR and repo reviews, blast-radius checks through real code, issue triage, `shortcut:` debt ledgers, and project runbook proposals. |

### `caliper-security` — Security & Pre-Production

All defensive security modules live inside [`skills/caliper-security/`](skills/caliper-security/) behind one lightweight router (with starter [`templates/SECURITY.md`](skills/caliper-security/templates/SECURITY.md) and [`check_security.py`](skills/caliper-security/caliper-preprod/check_security.py)).

| Module | What It Enforces |
| :--- | :--- |
| **[`caliper-secure-code`](skills/caliper-security/caliper-secure-code/SKILL.md)** | CodeGuard, OWASP Top 10:2025 & **API Security Top 10 (2023)**, JWT/OAuth 2.1/CSRF, XSS/`postMessage`/prototype pollution, XXE/uploads/log safety, and Rust memory safety (`#![forbid(unsafe_code)]`, `// SAFETY:`, checked math, zero untrusted `.unwrap()`). |
| **[`caliper-crypto`](skills/caliper-security/caliper-crypto/SKILL.md)** | Modern AEAD/KDF/PQC agility, UTF-8 byte `compare_digest`, mutable key zeroization, pre-validate-before-unlock + sidecar lockout, crash-safe vault publication, anti-rollback checkpoints, and versioned envelopes. |
| **[`caliper-threat`](skills/caliper-security/caliper-threat/SKILL.md)** | STRIDE, attack trees, allowlisted privacy-safe audit logs, auth/RBAC/session fixation/refresh rotation, multi-tenant authorization regression checks (incl. status/replay routes), **AI/LLM & agent security (OWASP LLM / MITRE ATLAS)**, compliance pointers (`SOC 2`/`ISO 27001`/`PCI`/`GDPR`), and postmortem loops. |
| **[`caliper-pentest`](skills/caliper-security/caliper-pentest/SKILL.md)** | Explicit authorization/safety gates, authorized Strix & Shannon API/web/white-box workflows, severity triage, root-cause patching, and PoC re-verification loops. |
| **[`caliper-hardening`](skills/caliper-security/caliper-hardening/SKILL.md)** | Headers/CSP/cookies/WebView/mobile, CI SHA-pinning/OIDC/SBOM, **SLSA v1.2 provenance**, credential rotation, **Kubernetes PodSecurity/NetworkPolicy & STRICT mTLS**, Counter-REA/BLA defensive weave, and Rust release hardening (`clippy`, `cargo audit`/`deny`, fuzzing). |
| **[`caliper-overwatch`](skills/caliper-security/caliper-overwatch/SKILL.md)** | Full-stack pre-push guard intercepting `git push`/PR/merge across outgoing diffs and full repo (`--all`): blocked secret/key/DB files, conflict markers, large binaries, debug breakpoints, `check_security.py`, missing-test warnings, and [`check_prepush.py`](skills/caliper-security/caliper-overwatch/check_prepush.py). |
| **[`caliper-preprod`](skills/caliper-security/caliper-preprod/SKILL.md)** | Deploy-intercepting 8-category Ship Gate (`SEC`, `DB`, `CODE`, `DEP`, `AI`, `DEPLOY`, `FE`, `OBS`) with single verdict policy (`PASS` / `INCOMPLETE` / `BLOCKED`), linked `caliper-audit`/`caliper-verify` evidence, and [`check_security.py`](skills/caliper-security/caliper-preprod/check_security.py). |

---

## Reinforcement Loop

Every project gets sharper over time instead of repeating the same design mistakes:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/loop-dark.svg?v=3" />
    <source media="(prefers-color-scheme: light)" srcset="assets/loop-light.svg?v=3" />
    <img src="assets/loop-light.svg?v=3" alt="Caliper reinforcement loop: Read DESIGN.md, Build with caliper-design, Verify with Audit and check_hig.py, Learn by writing back rules" width="100%" />
  </picture>
</p>

Rules in `.caliper/` (`DESIGN.md`, `RUNBOOK.md`, `SECURITY.md`) stay sharp by policy: **max 10 priority-sorted rules per category**, superseded items pruned, repeated mechanical rules promoted into lint checks or shared tokens.

---

## MCP Integration

**Skills vs. MCP:** Caliper intentionally ships as **Skills** (progressive disclosure, zero background processes, zero startup latency) rather than forcing an unnecessary MCP server. Pair Caliper with live MCP servers when you want real external data:

| MCP Server | Why Pair With Caliper |
| :--- | :--- |
| **Mantine MCP** | Live component docs, prop types, and theming APIs for `caliper-systems` (useful even in non-Mantine Tailwind/Radix projects). |
| **Chrome DevTools / Playwright MCP** | Lets your agent capture real rendered screenshots, inspect computed contrast/CLS, run interactive axe accessibility scans, and verify `caliper-audit` fixes visually. |
| **MCP Inspector** *(optional CLI/UI)* | Tests MCP server tool contracts (`tools/list`, `tools/call` valid/boundary args, structured errors) during `caliper-verify`. |

Configure MCP servers in your host's `mcp_config.json` (e.g., `~/.gemini/config/mcp_config.json` or `.agents/mcp_config.json`):

```json
{
  "mcpServers": {
    "mantine": {
      "command": "npx",
      "args": ["-y", "@mantine/mcp-server"]
    }
  }
}
```

> **Why opt-in?** Caliper stays **zero-dependency** and offline-friendly (no forced Node.js process or duplicate MCP collisions). Add the snippet only on machines or React repos that want live Mantine component docs.

---

## CLI Checkers

[Design token workflow](skills/caliper-design/caliper-systems/references/design-tokens.md) adds Google-compatible machine-readable values to `.caliper/DESIGN.md`. Use the optional adapter to validate and export tokens. Prose-only contracts still work through the same project path.

The [skill evaluation pilot](evals/skillsbench/README.md) compares a pinned Caliper revision, an updated working tree, and a no-skill control on matched tasks. It reports observed skill reads and deterministic task scores separately.

The [Notes browser evaluation](evals/caliper-design/motion-layout.md) exercises Caliper's motion interruption and layout-shift checks. Its [design contract](evals/caliper-design/DESIGN.md) shows how to keep a measured correction as a project rule with a rerunnable check.

#### Verified Evaluation Status

| Evaluation | Kind | Recorded Result |
| :--- | :--- | :--- |
| [Notes motion & layout](evals/caliper-design/motion-layout.md) | Real Chrome regression fixture | Late-status shift: `32 CSS px` → `0 CSS px` · CLS `390px`: `~0.0097` → `0` · CLS `1440px`: `~0.0022` → `0` |
| [Router description coverage](evals/triggers/check_triggers.py) | Offline deterministic check (not a live model test) | `14/14` pass (`11` positive prompts, `3` near-miss negatives) |
| [SkillsBench pilot](evals/skillsbench/README.md) | Live Codex CLI model eval | Harness included; **no live LLM pass-rate or activation numbers published yet** |

> Before/after UI redesign screenshot pairs and live LLM benchmark tables are not yet published — we only list measured outcomes verified in this repository.

### `check_hig.py` (WCAG & HIG)

[`check_hig.py`](skills/caliper-design/caliper-audit/check_hig.py) checks WCAG text contrast and platform target measurements with Python 3. Use the [platform audit guide](skills/caliper-design/caliper-audit/references/platform-audit.md) for scope and source-backed findings. Exit `0` means the measured checks passed, `1` flags a missed threshold, and `2` indicates invalid input.

```bash
# Normal text contrast (WCAG AA >= 4.5:1)
python3 skills/caliper-design/caliper-audit/check_hig.py contrast "#0D6E67" "#FAF8F5"
# Contrast Ratio: 5.75:1 (min 4.5:1) [PASS]

# Large text (>= 3.0:1)
python3 skills/caliper-design/caliper-audit/check_hig.py contrast "#D4534A" "#FAF8F5" --large
# Contrast Ratio: 3.86:1 (min 3.0:1) [PASS]

# Native macOS target, measured in points
python3 skills/caliper-design/caliper-audit/check_hig.py target 32 32 --platform macos

# Batch scorecard (starts at 100, -10 per violation)
python3 skills/caliper-design/caliper-audit/check_hig.py batch audit.json --details
```

<details>
<summary><strong>Sample <code>audit.json</code></strong></summary>

```json
{
  "checks": [
    { "type": "contrast", "name": "body-light", "fg": "#111318", "bg": "#FFFFFF" },
    { "type": "contrast", "name": "heading-large", "fg": "#4B5563", "bg": "#FFFFFF", "large": true },
    { "type": "target", "name": "primary-cta", "w": 160, "h": 44, "platform": "web" }
  ]
}
```

</details>

### `check_ui.py` (Web UI Detector)

List named rules, scan selected or Git-changed web files, and inspect active and stale inline waivers with the optional Impeccable CLI. See the [Caliper Audit detector workflow](skills/caliper-design/caliper-audit/references/ui-detector.md).

### `check_security.py` (Static Security & Pre-Prod Scanner)

[`check_security.py`](skills/caliper-security/caliper-preprod/check_security.py) is a zero-dependency Python 3 static scanner covering Python, JS/TS, **Rust**, SQL, YAML, Shell, Dockerfiles, and `.env` hygiene. It supports explicit `# caliper-ignore: <RULE_ID>` / `// caliper-ignore: <RULE_ID>` suppressions. Exit `0` means a completed scan with no blockers, exit `1` means findings at or above `--fail-on` (default `high`), and exit `2` means invalid input or incomplete coverage without a known blocker. JSON reports include scan coverage and omit source snippets.

```bash
# Default scan (blocks on Critical & High)
python3 skills/caliper-security/caliper-preprod/check_security.py .

# Machine-readable JSON or SARIF 2.1.0 for CI / Code Scanning
python3 skills/caliper-security/caliper-preprod/check_security.py . --json
python3 skills/caliper-security/caliper-preprod/check_security.py . --sarif > caliper-security.sarif

# Strict release mode (blocks on Medium too) or allow generic-only language coverage explicitly
python3 skills/caliper-security/caliper-preprod/check_security.py . --fail-on medium
python3 skills/caliper-security/caliper-preprod/check_security.py . --allow-partial
```

> **Note:** Included Python checks need no third-party packages. They are **pattern-based checks, not a replacement for tests, a full security scanner, or human review**. Languages without language-specific rules (Go, Java, Kotlin, Ruby, PHP, C#, C/C++) receive secret, credential, connection-URL, and marker scanning only — exit `2` (`INCOMPLETE`) by default, or exit `0` with status **`PARTIAL`** (never `PASS`) when `--allow-partial` is explicitly passed. Pair `check_security.py` with `pip-audit` / `npm audit` / `cargo audit` (when `rustc`/`cargo` is installed), authorization review, and live staging tests.

### `check_prepush.py` (Pre-Push Overwatch Guard)

[`check_prepush.py`](skills/caliper-security/caliper-overwatch/check_prepush.py) checks outgoing commits + working tree (or all tracked files with `--all`) for blocked secret/key/DB files, merge conflict markers, large accidental files (`>= 2 MB` / `>= 10 MB`), Python debugger breakpoints, `check_security.py` findings (`O(1)` repo scan above 10 changed files, fail-closed on exit `2`), and missing-test notes. Exit `0` = `PASS`, `1` = `BLOCKED`, `2` = `INCOMPLETE`.

```bash
# Default fast guard on outgoing commits + working tree
python3 skills/caliper-security/caliper-overwatch/check_prepush.py .

# Full tracked-repository audit (before release / production merge)
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --all

# Strict JSON or SARIF 2.1.0 output for CI or lefthook
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --fail-on medium --json
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --all --sarif > caliper-overwatch.sarif
# In repos with Go/Java/Kotlin/Ruby/PHP/C#/C/C++, opt into PARTIAL (exit 0; still blocks on secrets & real errors)
python3 skills/caliper-security/caliper-overwatch/check_prepush.py . --allow-partial
```

### CI & Git Hook Enforcement (Deterministic, Not Prompt-Only)

Run Caliper's checkers automatically in CI or Git hooks so enforcement does not depend on an agent remembering to invoke them:

- **Reusable GitHub Actions workflow** ([`.github/workflows/caliper-checks.yml`](.github/workflows/caliper-checks.yml)) — checks out the caller repo and Caliper separately at pinned refs, preserves scanner exit codes (`set -euo pipefail`), and records coverage gaps in SARIF `invocations[].toolExecutionNotifications`:
  ```yaml
  jobs:
    caliper:
      uses: monaalpatel/caliper/.github/workflows/caliper-checks.yml@<commit-sha>
      with:
        caliper_ref: <commit-sha>
        fail_on: high
        run_overwatch: true
        allow_partial: false # set true only if your repo has Go/Java/C/C++/etc. and you accept secret/marker-only coverage
        sarif_output: caliper-security.sarif
  ```
- **`.pre-commit-config.yaml`** *(local hook referencing your Caliper checkout)*:
  ```yaml
  repos:
    - repo: local
      hooks:
        - id: caliper-overwatch
          name: Caliper Overwatch pre-push guard
          entry: python3 ~/tools/caliper/skills/caliper-security/caliper-overwatch/check_prepush.py .
          language: system
          pass_filenames: false
          stages: [pre-push]
  ```
- **`lefthook.yml`**:
  ```yaml
  pre-push:
    commands:
      caliper-overwatch:
        run: python3 ~/tools/caliper/skills/caliper-security/caliper-overwatch/check_prepush.py .
  ```

### `check_release_evidence.py` (Release Evidence Ledger)

[`check_release_evidence.py`](skills/caliper-security/caliper-preprod/recipes/check_release_evidence.py) validates a Ship Gate JSON evidence ledger against an exact commit SHA or artifact digest (`SCAN`, `SEC`, `DB`, `CODE`, `DEP`, `AI`, `DEPLOY`, `FE`, `OBS`). Exit `0` = `PASS`, `1` = `BLOCKED`, `2` = `INCOMPLETE`. See [`RELEASE-REVIEW.md`](skills/caliper-security/caliper-preprod/recipes/RELEASE-REVIEW.md) for the optional Goose summary adapter.

```bash
python3 skills/caliper-security/caliper-preprod/recipes/check_release_evidence.py \
  --release sha256:example /path/to/release-evidence.json
```

### Workflow Evidence Tools

Three zero-dependency Python 3 helpers turn review observations into repeatable, machine-readable checks (adapted from the workflow references in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md#repository-workflow-references)):

| Tool | Command | Exit Codes |
| :--- | :--- | :--- |
| **[`compare_interactions.py`](skills/caliper-design/caliper-craft/compare_interactions.py)** | `python3 skills/caliper-design/caliper-craft/compare_interactions.py <snapshots.json>` | `0` preserved · `1` changed · `2` incomplete/invalid |
| **[`check_impact_trace.py`](skills/caliper-backend/caliper-spec/check_impact_trace.py)** | `python3 skills/caliper-backend/caliper-spec/check_impact_trace.py <trace.json>` | `0` configured/observed · `1` inferred/unknown · `2` invalid |
| **[`inspect_release_zip.py`](skills/caliper-security/caliper-hardening/inspect_release_zip.py)** | `python3 skills/caliper-security/caliper-hardening/inspect_release_zip.py <package.zip>` | `0` inventoried · `1` review items/gaps · `2` unreadable/unsupported |

- **UI redesign replay:** [`compare_interactions.py`](skills/caliper-design/caliper-craft/refinement.md#compare-behavior-snapshots) compares named before/after observations from the same scope (`changed`, `preserved`, `unverified`).
- **Impact tracing:** [`check_impact_trace.py`](skills/caliper-backend/caliper-spec/references/codebase-mapping.md#check-the-trace-before-reporting) checks hop continuity, `file:line` citations, index staleness/exclusions, and weakest-hop confidence per environment.
- **Release ZIP inventory:** [`inspect_release_zip.py`](skills/caliper-security/caliper-hardening/SKILL.md#3-defensive-anti-re--counter-rea-packaging-owned-builds-only) records SHA-256 digest, tool version, member names, source-map/debug artifacts, and nested archive coverage gaps without extracting the ZIP.

---

## Automated Quality Gates

Every push and pull request runs [`scripts/validate.py`](scripts/validate.py) and **all 16 unit test suites (`101` tests)** across **Python 3.11 & 3.12** via [GitHub Actions](.github/workflows/ci.yml) (`permissions: contents: read`):

- **Manifest, hooks & assets:** strict `plugin.json` schema, all 6 agent hook JSON configs + `--host` smoke tests, XML validation (with `DOCTYPE`/`ENTITY` rejection) for every SVG in `assets/`.
- **Agent Skills spec:** zero BOM, valid frontmatter, `name == folder`, `[a-z0-9-]`, length caps, `<= 500` lines.
- **Link & leak hygiene:** every relative Markdown link resolves inside the repo; zero secrets or local paths.
- **Design & security checks:** `DESIGN.md` & `SECURITY.md` 10-rule caps enforced; **16 default light/dark/warm-ledger color pairs** pass WCAG AA (`>= 4.5:1`); `check_hig.py`, `check_security.py`, update/release helpers, workflow evidence tools, standalone-install smoke tests, description-coverage checks, and all 101 unit tests pass.
- **Automated releases on `main`:** [`.github/workflows/release.yml`](.github/workflows/release.yml) automatically tags and publishes a GitHub Release when a merged PR bumps `plugin.json`, or opens a `chore(release): vX.Y.Z` PR from Conventional Commits (`feat:` / `fix:` / `BREAKING CHANGE:`) without bypassing branch protection.

Run locally before opening a PR:

```bash
python3 scripts/validate.py && python3 -m unittest discover -s tests -v
```

---

## Updates & Notifications

Caliper never silently modifies your machine. Pick whichever update path fits you:

- **Automatic `SessionStart` Yes / No prompts (one shared engine, per-host configs):**
  Checks GitHub Releases at most once every 24h (5s cap, silent when up to date or offline). Replying **Yes** runs `scripts/update.py --yes` (safe `git pull --ff-only origin main` on clean `main` checkouts only); replying **No** snoozes that version for 24h. Disable anytime with `CALIPER_NO_UPDATE_CHECK=1`.

  | Host | Config File | Setup |
  | :--- | :--- | :--- |
  | **Antigravity** | [`hooks.json`](hooks.json) | **Auto-active** when plugin is enabled (`"enabled": false` to disable) |
  | **Claude Code** | [`hooks/claude/hooks.json`](hooks/claude/hooks.json) | Merge into `~/.claude/settings.json` |
  | **VS Code / GitHub Copilot** | [`hooks/vscode/caliper-update.json`](hooks/vscode/caliper-update.json) | Copy into `.github/hooks/caliper-update.json` *(includes Windows `python` command)* |
  | **Devin AI** | [`hooks/devin/hooks.v1.json`](hooks/devin/hooks.v1.json) | Copy into `.devin/hooks.v1.json` *(or run `devin plugins update`)* |
  | **Cursor** | [`hooks/cursor/hooks.json`](hooks/cursor/hooks.json) | Copy to `~/.cursor/hooks.json` *(or project `.cursor/hooks.json`)* |
  | **OpenAI Codex CLI** | [`hooks/codex/hooks.json`](hooks/codex/hooks.json) | Copy to `~/.codex/hooks.json`, set `[features] hooks = true` in `~/.codex/config.toml`, and trust via `/hooks` |
  | **Windsurf / OpenCode / others** | *(no standard `SessionStart` hook yet)* | Use the **universal daily OS notifier** below, `npx skills update`, or GitHub Releases Watch |

- **Universal daily + login/boot OS notifier (works with *every* IDE — Linux `cron`, macOS `launchd`, Windows Task Scheduler):**
  ```bash
  # Daily 10:00 + on PC login/boot — clickable Yes / No popup (falls back to notify-only)
  python3 ~/tools/caliper/scripts/notify_update.py --install-schedule --interactive

  # Notify-only (shows version + update command, never modifies files)
  python3 ~/tools/caliper/scripts/notify_update.py --install-schedule

  # Optional: auto-update clean main checkouts + notify when updated
  python3 ~/tools/caliper/scripts/notify_update.py --install-schedule --auto-update --hour 10 --minute 0

  # Daily schedule only (skip login/boot trigger), inspect, or remove anytime
  python3 ~/tools/caliper/scripts/notify_update.py --install-schedule --interactive --no-on-login
  python3 ~/tools/caliper/scripts/notify_update.py --status
  python3 ~/tools/caliper/scripts/notify_update.py --uninstall-schedule
  ```
- **GitHub notifications (zero setup):** click **Watch → Custom → Releases** on [`monaalpatel/caliper`](https://github.com/monaalpatel/caliper), or subscribe to the [Releases Atom feed](https://github.com/monaalpatel/caliper/releases.atom).
- **Opt-in update check (other agents / CLI, zero deps, 24h ETag cache, zero telemetry):**
  ```bash
  python3 ~/tools/caliper/scripts/check_update.py            # silent if up to date
  python3 ~/tools/caliper/scripts/check_update.py --json     # machine-readable status
  python3 ~/tools/caliper/scripts/check_update.py --check-exit  # exit 10 if newer release exists
  ```
  Disable anytime with `CALIPER_NO_UPDATE_CHECK=1` or `NO_UPDATE_NOTIFIER=1` (auto-skipped in `CI=true`).
- **Pull the latest release:**
  - Safe Git updater: `python3 ~/tools/caliper/scripts/update.py --yes` *(or `--dry-run`)*
  - Antigravity symlink: `git -C ~/tools/caliper pull`
  - Antigravity installer: re-run `install.sh` / `install.ps1`
  - Agent Skills CLI: `npx skills update`

> **Windows note:** Hook configs default to `python3`. If Windows only has `python` on `PATH`, update the hook command to `python` (the VS Code / Copilot config already includes a `"windows"` override).

---

## Repository Structure

```text
caliper/
├── .github/                  # CI & release workflows, Dependabot, Issue & PR templates
├── assets/                   # Unified logo + warm drafting-blueprint social preview, banners & loop SVGs
├── evals/                    # Design, verification & SkillsBench evaluation pilots
├── hooks/                    # Optional SessionStart configs (claude, vscode, devin, cursor, codex)
├── rules/AGENTS.md           # Always-on invariants while plugin is enabled
├── scripts/
│   ├── install.sh            # One-command macOS/Linux Antigravity installer
│   ├── install.ps1           # One-command Windows PowerShell Antigravity installer
│   ├── check_update.py       # Zero-dep, 24h ETag-cached GitHub Release checker
│   ├── session_update_hook.py # Shared SessionStart adapter for all 6 agent hosts
│   ├── notify_update.py      # Cross-OS daily desktop notifier (cron / launchd / schtasks)
│   ├── update.py             # Safe --ff-only Git updater & 24h snooze helper
│   ├── release_version.py    # Conventional Commits SemVer helper for CI releases
│   └── validate.py           # Spec, hook, link, leak, SVG, token & cap validator
├── skills/
│   ├── caliper-design/       # Design router, 6 modules, init.py, DESIGN.md template, check_hig.py, check_ui.py & compare_interactions.py
│   ├── caliper-backend/      # Backend router, 6 modules, SPEC.md & RUNBOOK.md templates & check_impact_trace.py
│   └── caliper-security/     # Security router, 7 modules, SECURITY.md template, check_security.py, check_prepush.py & inspect_release_zip.py
├── tests/                    # 16 offline unit test suites (101 tests)
├── hooks.json                # Antigravity SessionStart update hook (auto-active)
├── plugin.json               # Antigravity plugin manifest
├── LICENSE                   # MIT License
├── THIRD_PARTY_NOTICES.md    # CC BY 4.0, MIT & security/backend attributions
├── CONTRIBUTING.md · CODE_OF_CONDUCT.md · SECURITY.md · CHANGELOG.md
```

---

## Roadmap

Caliper is built so sibling engineering packs drop cleanly into `skills/`:

| Pack | Status | Scope |
| :--- | :--- | :--- |
| **`caliper-design`** | **Shipped** | Apple HIG, Liquid Glass, 120fps motion, imagery, UX copy, WCAG/a11y/visual audits, React systems |
| **`caliper-backend`** | **Shipped** | Spec-first planning, API compatibility, durable writes, rolling migrations, verification & reviews |
| **`caliper-security`** | **Shipped** | OWASP/API Top 10, Rust safety, crypto/SLSA, STRIDE, AI/LLM, K8s/mTLS, hardening & Ship Gate |
| **Updates & Releases** | **Shipped** | Automated SemVer GitHub Releases, 6-host `SessionStart` hooks & universal OS daily notifier |

---

## Contributing & License

Contributions are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md). Report security or prompt-injection issues privately via [`SECURITY.md`](SECURITY.md).

- Code, scripts, manifests, and original structure: **[MIT License](LICENSE)**.
- Third-party design, backend, and security influences (including `unslop` under **CC BY 4.0** and `apple-hig-expert` under **MIT**, plus Apple HIG, Dieter Rams, W3C WCAG 2.2, Emil Kowalski, Mantine, OWASP Top 10:2025 / API / LLM, SLSA, STRIDE, and Rust safety idioms): **[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)**.
