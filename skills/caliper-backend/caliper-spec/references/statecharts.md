# Statecharts

Use a chart when event order, retry, cancellation or recovery makes a lifecycle difficult to review. Render the smallest view that explains the behavior or counterexample.

1. **Map the implementation.** Find the actual state fields and their writers, the entry points that send events, and the checks and effects each transition triggers. Record the source location for each transition. Show where transactions and acknowledgements end. If two effects can be observed separately or interleave, give them separate transitions.
2. **Chart the lifecycle.** Use a Mermaid state diagram or the repository's existing diagram format. Name the initial and terminal states, event, guard and effect. Show relevant failure, retry, cancellation and recovery paths. Track concurrent regions independently where possible and show where they share a guard or state. State the bounds and what the view omits.
3. **Use the checker graph when available.** For TLA+ with TLC, add `-dump dot,actionlabels <file>` to the recorded check command. Keep the raw reachable-state graph when it helps verify a projection. A summary can group states only when its labels preserve differences relevant to the invariant. If the graph is too large, show the relevant slice or the counterexample and say what was omitted.
4. **Explain failing paths.** Mark the exact invariant and ordered steps that broke it. Keep the raw trace and map each action to an actual event and source location. Replay it against implementation when feasible. If a modeled step cannot happen, investigate model drift before calling it a product bug.
5. **Hand off the evidence.** Include the diagram source, generation command and checker verdict if applicable. Label source-derived diagrams and checker-derived graphs by how they were obtained. For theorem-prover work, a dependency diagram can explain proof obligations. Preserve unproven branches and trusted assumptions in that view.

See `evals/caliper-verify/model/README.md` in the full Caliper repository for a checked state graph and browser replay. See [TLC command-line usage](https://github.com/tlaplus/tlaplus/blob/v1.7.4/USE.md) for state graph export.
