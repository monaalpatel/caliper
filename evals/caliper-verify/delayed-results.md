# Delayed AI Result Evaluation

The [reference fixture](../../tests/test_delayed_ai_results.py) uses a controllable AI result, a temporary SQLite database, and an in-process capture transport. It runs the worker and dispatcher entry points, reads committed state through a separate connection, and makes the ordering explicit with barriers. The production pattern in [Caliper Runtime](../../skills/caliper-backend/caliper-runtime/SKILL.md#5-delayed-results-and-revoked-work) applies to summaries, transcriptions, extraction jobs and other delayed enrichment.

Run from the Caliper checkout with Python 3.11 or later.

```sh
python3 -m unittest discover -s tests -p test_delayed_ai_results.py -v
```

| Intervening operation | Required observation |
| --- | --- |
| Delete while generation is held | No record, no outbox entry, no transport call. |
| Delete and re-create the same ID | Replacement remains untouched and there is no stale send. |
| Supersede and complete the new generation before the old one | Only the newer result persists and sends. |
| Revoke retention before or during generation | A job started after revocation does not call the provider. A result already pending is discarded without a write or send. |
| Revoke sends while generation is held | The retained result remains local and creates no outbox entry. |
| Delete, revoke sends, or supersede after queuing | The dispatcher suppresses invalidated deliveries. A new valid delivery still sends. |
| Complete the current job and drain the queue twice | One committed result and one recorded send. |

For negative controls, run the tests against separate scratch copies. Replace the missing-record no-op with an insert fallback to expose a resurrected row. Remove the delivery permission predicate to expose a transport call after revocation. Remove the queued generation match to expose a duplicate delivery. Preserve the original assertions.

This fixture models ordered local transactions and a synchronous capture transport. It does not run a live model or send externally. It does not establish an external provider's behavior after send initiation, crash recovery during dispatch, or exactly-once delivery across network failures.
