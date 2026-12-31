# Router Trigger Evaluation Set

[`cases.json`](./cases.json) lists **11 positive** workflow prompts (bug fix, database migration, API validation, interface refactor, caching/performance, UI refinement, CLS/accessibility audit, design tokens/prototyping, pre-push guard, Ship Gate scan, and threat modeling across Node, Python, Rust, C/C++, and SQL) plus **3 near-miss negative controls** that should not trigger a Caliper router.

## Offline Regression Check (Zero Dependencies)

```sh
python3 evals/triggers/check_triggers.py
```

This checks deterministically that every expected module exists and that every positive case's required trigger terms remain present in its router's `SKILL.md` description.

> **Important:** Lexical term coverage prevents silent description regressions, **not** proof of model routing quality. To measure real activation rate, false positives, pass rate, tokens, and time on a specific model, run [`cases.json`](./cases.json) through a live runner (`claude plugin eval` for Claude Code, or `evals/skillsbench/run.py` for Codex) with matched **with-skill** vs. **without-skill** arms.
