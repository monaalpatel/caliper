# Source-backed codebase mapping

Use this workflow to explain a path through unfamiliar code or check the impact of changing a shared contract. Start with one question and name the entry point, relevant runtime or deployment, and observable result. Record the revision or working-tree state so the map can be checked later.

1. **Find candidate paths.** Use a graph or language index already available to find entry points, callers and dependencies. Check its revision and file coverage where the tool exposes them. Use source search when the index is unavailable, stale or incomplete. Search route registration, configuration, generated bindings, plugin discovery or serialized names when they can connect the code at runtime.
2. **Verify each decisive link.** Record `from → to | relation | file:line or runtime observation | status`. Reuse Caliper Spec's `[KNOWN]`, `[INFERRED]` and `[UNKNOWN]` labels. An explicit registration can establish that an edge exists in source. Verify that the active configuration selects it before claiming the path executes. A complete path inherits the least certain status of the links it depends on.
3. **Close gaps that affect the decision.** Read the actual registration or dispatch site, inspect the selected configuration, or drive the relevant entry point in a disposable environment. When ruling out callers, name which files, configurations and dynamic mechanisms you checked. Keep unresolved paths explicit and name the observation that would settle each one.

For example, a graph can show that a provider adapter calls `enqueue`. Before treating an endpoint as affected by an `enqueue` change, verify which adapter the endpoint selects under its deployed configuration. If tenant flags affect selection, check both branches or scope the conclusion to the configuration you observed.

## Check the trace before reporting

Pass a trace to `python3 check_impact_trace.py <file>` or pipe the JSON to the script. Include one ordered candidate path per environment relevant to the decision. For independently evidenced alternatives, run each alternative as a separate trace. Give each hop the source locations that establish it, including the selection code and config for a config-gated binding.

```json
{
  "revision": "r16",
  "index": {"revision": "r15", "excluded": ["application.toml"]},
  "environments": {
    "staging": [
      {"from": "report-route", "to": "queue_report", "confidence": "configured",
       "sources": ["bindings.py:31", "application.toml:8"]},
      {"from": "queue_report", "to": "enqueue", "confidence": "configured",
       "sources": ["handlers.py:50"]}
    ],
    "production": [
      {"from": "report-route", "to": "handler selection", "confidence": "unknown",
       "sources": ["bindings.py:31"], "reason": "Production flag unavailable."}
    ]
  }
}
```

Use `index: null` when no index was used. A hop is `observed` when a scoped runtime observation verifies it (give the `observation` and its source or trace location). `configured` means source and available configuration support the hop. Use `inferred` or `unknown` with a `reason` when some evidence is missing. Cite identifier, version and paths from the actual artifacts. The script checks trace continuity, reports index coverage flags and retains each path's least confident hop. Exit `0` means the supplied paths are at least configured, `1` means at least one path depends on an inference or unknown, and `2` means the input was invalid. An index warning stays visible even when direct reads support a path. A trace covers the paths and environments supplied.
