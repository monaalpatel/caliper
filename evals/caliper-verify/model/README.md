# Save and Retry Model

One operation key and one note may produce at most one committed row, even if the first response fails after commit and the user retries. A success acknowledgement requires a committed row. The model describes the [browser evaluation fixture](../save-retry.cjs).

| Model action | Fixture behavior |
| --- | --- |
| Submit | The normal **Save note** form sends a POST with the same operation key on retry. |
| FailBeforeCommit | The first request returns 503 before SQLite inserts a row. |
| Commit | The insert commits. A duplicate key leaves the existing row in place. The control uses a fresh storage key on retry to bypass deduplication. |
| LoseAcknowledgement | The server truncates the first success response after committing, so the browser shows a retryable error. |
| Acknowledge | The browser receives the complete success response and shows **Note saved**. |
| Finish | A terminal stutter represents no further steps for this operation. |

## Statechart

This summary groups concrete states by phase. The checker graph preserves attempt and row count for each state.

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Pending: Submit
    Pending --> Retryable: Fail before commit on first attempt
    Pending --> Committed: Commit or replay same key
    Committed --> Retryable: Lose first acknowledgement
    Retryable --> Pending: Retry same key and payload
    Committed --> Saved: Receive acknowledgement
    Saved --> [*]
```

## Reproduce

From this directory, use Java 11 or later and [TLA+ tools v1.7.4](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4). Set `TLA2TOOLS_JAR` to the absolute path of the jar. The tested jar SHA-256 was `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`. The negative control should finish with TLC exit 12 and identify `AtMostOneWrite` as the violated invariant.

```sh
evidence=$(mktemp -d)
java -XX:+UseParallelGC -Djava.rmi.server.hostname=127.0.0.1 \
  -jar "$TLA2TOOLS_JAR" -workers 1 -metadir "$evidence/baseline-states" \
  -config SaveRetry.cfg -dump dot,actionlabels "$evidence/save-retry.dot" \
  SaveRetry.tla > "$evidence/pass.txt" 2>&1
baseline=$?
control=0
java -XX:+UseParallelGC -Djava.rmi.server.hostname=127.0.0.1 \
  -jar "$TLA2TOOLS_JAR" -workers 1 -metadir "$evidence/control-states" \
  -config DuplicateControl.cfg -dump dot,actionlabels "$evidence/duplicate-control.dot" \
  SaveRetry.tla > "$evidence/control.txt" 2>&1 || control=$?
printf 'Baseline exit %s, control exit %s. Evidence directory %s\n' "$baseline" "$control" "$evidence"
test "$baseline" -eq 0 && test "$control" -eq 12 &&
  grep -Fq 'Invariant AtMostOneWrite is violated.' "$evidence/control.txt"
```

Use the [browser eval instructions](../README.md) to replay both failure modes and the duplicate-write control on the actual HTTP and SQLite fixture. Compare the intermediate and final row counts with the graph and trace. If Graphviz is available, render the baseline graph with `dot -Tsvg "$evidence/save-retry.dot" -o "$evidence/save-retry.svg"`.

## Observed Scope

The clean configuration checked 10 reachable states (13 generated) and passed all three configured invariants. The control stopped at its first violation. The trace was submit, commit, acknowledgement lost, retry, and a second commit. The control graph covers the portion explored up to that failure.

The model covers one logical note, at most two sequential submissions, and a first-attempt failure at either side of the commit. The second attempt is assumed to complete. It does not establish liveness, concurrency guarantees, arbitrary retry counts, changed-payload behavior, or power-loss durability. Browser replay covers the listed cases and SQLite reopen. Reconcile this model with the fixture whenever its request, commit, or acknowledgement behavior changes.
