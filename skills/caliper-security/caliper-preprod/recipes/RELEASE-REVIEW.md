# Release Review Recipe

Use this read-only recipe when an operator wants a reproducible Ship Gate decision for one revision or artifact. Begin with the [Caliper Ship Gate](../SKILL.md). Reuse the project's actual CI, scan and staging results.

## Collect Evidence

1. Select the exact commit SHA or artifact digest. Run the required checks against that identity and record where each result can be reviewed. Run the security scanner at the default High threshold or a stricter threshold, and inspect both its exit code and reported coverage.
2. Prepare an evidence JSON object with keys `SCAN`, `SEC`, `DB`, `CODE`, `DEP`, `AI`, `DEPLOY`, `FE` and `OBS`. `SCAN` is the scanner result, separate from the wider security review. Each record has exactly `release`, `status` and `evidence` fields. Use a short result reference or a justification.
3. Record `BLOCKED` for any Critical or High finding or unresolved required blocker. Record `INCOMPLETE` for a coverage or evidence gap, `PASS` for verified evidence, and `NOT_APPLICABLE` with a reason for categories outside the release scope. `SCAN`, `SEC` and `CODE` always require evidence.

This partial example produces `INCOMPLETE` until the omitted checks are recorded.

```json
{
  "SCAN": {
    "release": "sha256:example",
    "status": "PASS",
    "evidence": "CI run 42, security scan completed with exit 0 and full coverage"
  },
  "AI": {
    "release": "sha256:example",
    "status": "NOT_APPLICABLE",
    "evidence": "The artifact has no model or agent integration"
  }
}
```

## Evaluate

From the Caliper root, point the verifier at the reviewed evidence file and pass the selected identity separately.

```sh
recipe_dir="$PWD/skills/caliper-security/caliper-preprod/recipes"
python3 "$recipe_dir/check_release_evidence.py" \
  --release sha256:example /path/to/release-evidence.json > gate-report.json
```

The command emits the machine-readable decision and returns **0** for `PASS`, **1** for `BLOCKED`, or **2** for `INCOMPLETE`. Missing, ambiguous or wrong-revision records cannot satisfy the gate. A reported blocker takes precedence over gaps and stays open until resolved. This command checks the evidence ledger. The operator must verify the underlying results and their provenance. A `PASS` does not authorize deployment.

## Optional Goose Summary

Validate and preview the [Goose adapter](goose-release-review.yaml) with Goose v1.64.0 or another compatible host. The preview reads the selected report and does not call a model.

```sh
goose recipe validate "$recipe_dir/goose-release-review.yaml"
goose run --recipe "$recipe_dir/goose-release-review.yaml" --render-recipe \
  --params "gate_report=$PWD/gate-report.json"
```

For a model-generated summary, use a configured Goose provider and a report approved for that provider. Include sanitized evidence references and omit secrets and raw diagnostic logs. Run it without profile extensions or a stored session. Goose v1.64.0 can still advertise its built-in skill loader. The recipe instructs the model to use only structured output.

```sh
goose run --recipe "$recipe_dir/goose-release-review.yaml" \
  --no-profile --no-session --quiet \
  --params "gate_report=$PWD/gate-report.json"
```

Use the Python report and exit code for automated decisions. The Goose response is a human-readable summary in structured JSON. A model may misstate a field even when the response matches the schema. Reviewers should use the original report when acting on a result. The recipe caps `settings.max_turns: 3` to prevent runaway loops (Goose defaults to 1000). If composed as a Goose subrecipe, pin non-overridable parameters via `sub_recipes[].values`. Keep Caliper's Ship Gate **fail-closed** — optional Goose tool inspectors such as `adversary.md` fail open on error. See the [Goose recipe reference](https://github.com/aaif-goose/goose/blob/v1.64.0/documentation/docs/guides/recipes/recipe-reference.md).
