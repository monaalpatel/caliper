# Formal Verification

Use this workflow for a particular invariant where the consequence is material and example tests leave meaningful gaps. Keep the verifier optional for normal Caliper use.

## Set the Property and Scope

- Write one property that could fail and the harm a failure would cause. State whether it is safety, liveness, or a property of the implementation. A check that asserts the desired outcome is reachable can expose a vacuous model.
- Use the project's existing verifier if it fits. TLC can enumerate the reachable states of a finite TLA+ model. A code-level verifier can check implementation properties within its supported scope. A proof assistant can check a theorem under explicit assumptions. Record tool and version.
- Map variables and actions to the tracked source. Document which writes are atomic, when a retry can occur, and which events can interleave. Record constants, bounds, fairness and environmental assumptions. For theorem checks, record admitted obligations and nonstandard axioms rather than inferring a closed proof from a successful compilation.

## Run and Replay

1. Run the exact checker command on the intended specification or code. Record configuration, exit status, checked properties, state count or theorem dependencies, and evidence path. A timeout, setup error, incomplete search or unresolved obligation leaves the relevant property unverified.
2. Run a targeted negative control that permits the failure the property is meant to catch. Confirm the checker fails on that property and shows a meaningful counterexample or unsatisfied obligation. Keep this control isolated from production code.
3. Use [Statecharts](../../caliper-spec/references/statecharts.md) to show the important transitions when useful. Turn any counterexample into plain-language actions and replay them on the real entry point or closest matching harness. If the code disagrees with a modeled action, determine which side diverged from the contract before changing a model or declaring a bug.
4. Record model-check results and implementation replay results with their individual scope. Give a rerun command, the shortest relevant failure path, and unchecked cases. See `evals/caliper-verify/model/README.md` in the full Caliper repository for a working TLC and browser example.

## Maintain the Check

Keep the property, source paths and revision, bound and tool pin alongside the model or in the project's verification guide. Record the last revision where model and implementation were compared.

On changes to covered code, run the existing check, compare the old and current atomic boundaries and writers, then update any stale model action and rerun the check and its control. Change the property only when its contract changed intentionally and cite the evidence for that decision. Classify the result as in sync, updated, implementation defect, or blocked. Advance the recorded revision only after restoring and verifying the mapping.
