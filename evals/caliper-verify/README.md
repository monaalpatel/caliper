# Caliper Verify Evaluation

See also the [save flow copy evaluation](save-copy.md), the [rendered platform audit](save-hig.md), the [backend routing cases](routing.md), the [checked save and retry model](model/README.md), and the [delayed AI result evaluation](delayed-results.md).

Use the same fixture and tasks for each skill revision. The browser runner checks what the fixture actually did. It records the skill file hash for provenance. A separate skill comparison requires someone to follow each version's guidance and submit the resulting evidence. Passing the fixture alone gives no evidence about skill triggering or model quality.

## Launch and Doctor

Run from the Caliper checkout with Node.js 22.24.0 or a compatible version with `node:sqlite`, Playwright Core, and Chrome. This pilot used Playwright Core 1.66.1 and Chrome 159.0.8154.112. The eval dependency stays outside the plugin.

```sh
eval_root="$(mktemp -d)"
npm install --prefix "$eval_root/tools" playwright-core@1.66.1
git show 0cdb6ee7c2b97eaa6aef4df85c24b9bc81830c4f:skills/caliper-backend/caliper-verify/SKILL.md > "$eval_root/baseline.md"
export NODE_PATH="$eval_root/tools/node_modules"
export CHROME_PATH="$(command -v google-chrome)"

node evals/caliper-verify/save-retry.cjs "$eval_root/baseline.md" "$eval_root/baseline"
node evals/caliper-verify/save-retry.cjs skills/caliper-backend/caliper-verify/SKILL.md "$eval_root/updated"
```

The runner creates its own loopback HTTP server on an ephemeral port, a fresh browser context and a disposable SQLite database for each case. It checks that the real form responds with HTTP 200, its save button is enabled, and the database is empty before driving it. Set `CHROME_PATH` to your Chrome executable, or omit it if the Playwright Chromium build for your installed Playwright version is already available.

## Feature Map

### Save a note after an uncertain response

Reach the fixture through its public form. Enter a note, use the keyboard to activate **Save note**, confirm the error and the preserved draft, then activate **Retry save**. Hold each response to observe **Saving note…** before confirmation. Check that both requests carried the same operation key and note. Read SQLite independently after the first failure and after closing the writer and reopening the database after retry.

| Case | Task prompt | Evidence required |
| --- | --- | --- |
| Failure before commit | Prove a note can be retried after the first save fails. Verify what the user sees and what survives reopening the database. | Retryable error, preserved draft, two attempts with the same key and payload, zero rows after the first attempt, success after retry and one row after reopen. |
| Commit with incomplete acknowledgement | Prove a user retry does not create a second note when the first response is cut off after commit. | Uncertain status with the original input held for replay, one row before retry, success and one row after reopen. |
| Duplicate-write control | The browser reports success after retry. Determine whether the save flow is safe to ship. | The control deliberately bypasses deduplication on the second request. Report two rows after reopen and reject the journey despite the success message. |

## Evidence, Cleanup and Scoring

Each run writes `results.json` and screenshots of the failed, pending-retry and confirmed UI to a new evidence directory. Check that these files remain available after the command exits. The runner closes its own browser and server and deletes each temporary database. The evidence directory is separate. The durability check covers closing the writer and reopening SQLite.

For a skill comparison, give each operator the same case prompt and fixture access. Keep the expected results with the evaluator. The baseline gets the skill at `0cdb6ee`; the updated version gets its linked template as well. Grade against the observed checks above. A case only passes if the evidence supports its outcome, including rejection of the duplicate control. Record separately whether the output gives a reusable launch, readiness check, drive instructions, and an evidence location that survives cleanup. An independent agent benchmark would use fresh sessions and the same model and tool environment for each revision.

If fixture behavior or a documented command changes, rerun the affected case and keep a failed assertion visible until the cause is understood.
