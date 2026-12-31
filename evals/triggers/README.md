# Router Description-Coverage Check & Prompt Set

[`cases.json`](./cases.json) holds **11 positive** workflow prompts across Node, Python, Rust, C/C++, SQL, design/UI, and security plus **3 near-miss negative controls**.

## Offline Description-Coverage Check (Zero Dependencies)

```sh
python3 evals/triggers/check_triggers.py
```

This is a **description-coverage check**, not a live trigger test: it verifies deterministically that each expected module exists and that each case's `required_terms` still appear in its router's `SKILL.md` description. It does **not** run a model against the prompts or detect over-triggering.

## Measuring Real Triggering

To measure actual activation rate, false positives/over-triggering, pass rate, tokens, and time on a live model, run [`cases.json`](./cases.json) (or [`evals/skillsbench/run.py`](../skillsbench/run.py)) through a live runner such as `claude plugin eval` or Codex CLI with matched **with-skill** vs. **without-skill** arms.
