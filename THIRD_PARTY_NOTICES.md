# Third-Party Notices & Attribution

Caliper's **code, scripts, plugin manifest, and structure** are licensed under the [MIT License](LICENSE).

Its **design-engineering principles and synthesized documentation** build on publicly shared ideas from the authors and standards below. Material was substantially rewritten, synthesized, and reorganized into original modules; no verbatim upstream skill bundles are redistributed.

---

## Creative Commons Attribution 4.0 (CC BY 4.0)

- **`unslop`** — Created by Damir Sokolovsky ([@heydamir](https://x.com/heydamir), [heydamir.design/unslop](https://heydamir.design/unslop))
  - License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode)
  - Influence / changes made: Direction-setting structure, 9-pass redline order, neutral ramp guidance, and anti-slop ban list were adapted and condensed into `skills/caliper-design/caliper-craft/SKILL.md`.

## MIT-Licensed Influences

- **`apple-hig-expert`** — Created by Alireza Rezvani
  - License: MIT
  - Influence / changes made: Measurable contrast/tap-target audit methodology and 100-point scorecard rubric inspired `skills/caliper-design/caliper-audit/check_hig.py` (clean-room stdlib implementation) and `skills/caliper-design/caliper-audit/SKILL.md`.

- **`pstack`** — Copyright (c) 2026 Lauren Tan
  - License: [MIT](https://github.com/cursor/plugins/blob/572c116/pstack/LICENSE)
  - Influence / changes made: Project-local verification and maintenance, blast-radius review and confidence ladder, premise testing, verifiable work steps, append-only decision trails, benchmark checks, behavioral testing, subtract-before-you-add / build-the-lever, fix-at-highest-level escalation, state modeling, and issue triage informed Caliper's original backend guidance and verification template.

  - Poteto Mode, Statechart, and the formal verification creation and maintenance workflows informed Caliper's task playbooks and verifier references. Caliper's save and retry model is based on its own browser fixture.

- **`ux-writing-skill`** — Copyright (c) 2026 Christopher Greer
  - License: [MIT](https://github.com/content-designer/ux-writing-skill/blob/4fe50e7/LICENSE)
  - Influence / changes made: The [UX writing references](https://github.com/content-designer/ux-writing-skill/tree/4fe50e7/references) informed Caliper's original product voice chart, four-pass editing order, situation-based tone guidance, accessibility/localization copy checks, and review of copy across a full flow.

- **`apple-design-skill`** — Copyright (c) 2026 Peilin Wu
  - License: [MIT](https://github.com/dickwu/apple-design-skill/blob/1a49b22/LICENSE)
  - Influence / changes made: The [review workflow, 5-lens severity order, code-audit checks, and cross-platform mapping](https://github.com/dickwu/apple-design-skill/tree/1a49b22) informed Caliper's original platform audit process and finding format. The [upstream notice](https://github.com/dickwu/apple-design-skill/blob/1a49b22/NOTICE.md) distinguishes original MIT material from Apple's HIG text; Caliper links directly to Apple's guidance and uses original summaries.

- **`emilkowalski/skills`** — Copyright (c) 2026 Emil Kowalski
  - License: [MIT](https://github.com/emilkowalski/skills/blob/3ee2f06/LICENSE)
  - Influence / changes made: The [skills snapshot](https://github.com/emilkowalski/skills/tree/3ee2f06) (`improve-animations`, `fix-layout-shift`, `learn-taste`) informed Caliper's original motion-reversal checks, before/after layout-shift measurement, and 5-signal design correction workflow.

## Apache-2.0-Licensed Influences

- **`impeccable`** — Copyright 2025 Paul Bakaus
  - License: [Apache-2.0](https://github.com/pbakaus/impeccable/blob/main/LICENSE)
  - Influence / changes made: The [upstream repository](https://github.com/pbakaus/impeccable) informed Caliper's optional `check_ui.py` detector adapter (named rules, inline waiver review, `--show-suppressed`), craft-floor checks, and original critique/refinement workflows.

- **`design.md`** (Google Labs)
  - License: [Apache-2.0](https://github.com/google-labs-code/design.md/blob/main/LICENSE)
  - Influence / changes made: The [alpha token format](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md) informed Caliper's token layer. Caliper's optional adapter delegates lint and export to the separately installed [Google DESIGN.md CLI](https://github.com/google-labs-code/design.md) and adds `--require` export verification.

- **`goose`** — Copyright 2024 Block, Inc.
  - License: [Apache-2.0](https://github.com/aaif-goose/goose/blob/v1.64.0/LICENSE)
  - Influence / changes made: The [Goose recipe format](https://github.com/aaif-goose/goose/blob/v1.64.0/documentation/docs/guides/recipes/recipe-reference.md) (`extensions: []`, required `file` parameters without defaults, `settings.max_turns`, `indent()` filtering, structured `response.json_schema`, and fail-closed notes vs. optional tool inspectors) informed Caliper's optional release-review adapter. The adapter uses Caliper's own Ship Gate policy.

## Standards & Public Design References

- **SkillsBench** — The [published benchmark](https://github.com/benchflow-ai/skillsbench) informed Caliper's paired skill and no-skill comparison, synthetic fixtures, and independent graders. Caliper's pilot tasks and runner are original.
- **Natively** — Its [meeting persistence flow](https://github.com/Natively-AI-assistant/natively-cluely-ai-assistant/blob/0756202/electron/MeetingPersistence.ts) was studied as a problem case for stale writers, deletion during AI processing, and ungrounded/failed model outputs. It uses the [Natively Personal Use Source License](https://github.com/Natively-AI-assistant/natively-cluely-ai-assistant/blob/0756202/LICENSE) (source-available, non-commercial); no Natively code, prompts, or workflows are copied — Caliper's guidance and SQLite fixture are original.
- **Apple Human Interface Guidelines** & WWDC *Designing Fluid Interfaces* — Apple Inc. (Liquid Glass material hierarchy, spring damping/response, accessibility targets, optical typography).
- **Dieter Rams** — *Ten Principles for Good Design* (critique framework adapted in `skills/caliper-design/caliper-audit/SKILL.md`).
- **W3C WCAG 2.2** Level A & AA — W3C Web Accessibility Initiative (contrast luminance formula, semantic HTML, keyboard focus, ARIA rules).
- **Emil Kowalski** — Public web animation, gesture, and design-engineering writings (frequency gates, compositor-only properties, interruptibility, mobile-native CSS).
- **Mantine** — Component API, theming, and accessibility documentation patterns (`skills/caliper-design/caliper-systems/SKILL.md`).
- **Engineering Workflow & Backend Influences** — Ideas synthesized into `skills/caliper-backend/` from public engineering standards including Ponytail (`MIT`, lean diffs & review), Gravitas (`MIT`, evidence-backed verification), Spec-Kit / Specification-Driven Development, SaaS soft-delete/idempotency patterns, FastAPI/Pydantic v2, and SQL expand-contract migrations.
- **Security & Pre-Production Influences** — Defensive principles synthesized into `skills/caliper-security/` from OWASP Top 10:2025, OWASP API Security Top 10 (2023), OWASP LLM / MITRE ATLAS, STRIDE threat modeling, Kubernetes Pod Security Standards & mTLS zero-trust practices, Rust memory-safety idioms (`#![forbid(unsafe_code)]`, `// SAFETY:` invariants, checked arithmetic, release hardening), CodeGuard secure-by-default guidance, Strix / Shannon authorized pentest triage workflows, Blind LLM Agents (BLA) / Counter-REA defensive hardening concepts, and Ship-Gate pre-production checklists. No external exploit binaries or verbatim rule catalogs are bundled.

## Repository Workflow References

- [**Craft Anything**](https://github.com/storytold/craft-anything/blob/2311716fb2e098c46672172d2c00be723284b57d/crates/ai/src/rebuild/self_check.rs) (MIT or Apache-2.0, ArtCraft Team and contributors) informed [reference acceptance and replay](skills/caliper-design/caliper-prototype/reference-replay.md). Caliper adapts the observation, build and per-claim check loop for original designs and keeps skipped cases visible.
- [**Matt Pocock's skills**](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/codebase-design/DEEPENING.md) (MIT, Matt Pocock) informed the [shared interface review](skills/caliper-backend/caliper-review/interface-review.md), including the deletion test, dependency-specific verification, and testing obligations through the public interface.
- [**Superpowers**](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/systematic-debugging/SKILL.md) (MIT, Jesse Vincent) informed [boundary probes](skills/caliper-backend/caliper-verify/references/boundary-probes.md), including tracing the first divergence, testing competing explanations, and replaying the original entry point after a fix.
- [**Hallmark**](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/scripts/sloplint.mjs) (MIT, Hallmark contributors) informed [Caliper's snapshot comparator](skills/caliper-design/caliper-craft/compare_interactions.py). Caliper compares named runtime observations supplied by the project's harness and distinguishes changed, preserved and unverified behavior.
- [**Graphify**](https://github.com/Graphify-Labs/graphify/blob/ceb04c798b4043608bfa890b1eb2483cd0abc16f/graphify/serve.py) (Apache-2.0, with prior contributions under MIT as described in its [NOTICE](https://github.com/Graphify-Labs/graphify/blob/ceb04c798b4043608bfa890b1eb2483cd0abc16f/NOTICE)) informed [Caliper's impact trace checker](skills/caliper-backend/caliper-spec/check_impact_trace.py). Caliper applies weakest-hop confidence to supplied deployment paths and retains the source, configuration and index coverage facts.
- [**REA**](https://github.com/morluto/rea/blob/ec47190da03da0f7022cb23c2f8bcf3c95c120a9/docs/reference/mcp-contracts.md) (MIT, morluto) informed [Caliper's release ZIP inventory](skills/caliper-security/caliper-hardening/inspect_release_zip.py), which ties member-name evidence and its coverage limits to an artifact digest and inspector version.

If you believe an attribution is missing or inaccurate, please open an issue or pull request.
