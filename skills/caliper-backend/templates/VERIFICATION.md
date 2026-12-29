# Project Verification

Fill this from repository sources and a live run. Replace each placeholder with a confirmed value, command, or explicit gap. Start with one critical journey. Keep the entry point, observables and evidence specific enough for someone new to the repo to repeat it.

## Launch

- Surface and source entry point `<route, command, or other public entry point and source path>`
- Prerequisites `<runtime, build, auth, fixture, config and tool versions>`
- Start `<exact command from checkout to usable instance>`
- Isolation `<disposable data directory, test account or database, and port strategy>`
- Ready when `<user-facing readiness signal>`

## Doctor

- Run `<exact read-only check>` before driving a fresh instance and again after an unexpected failure.
- Expect `<correct build or revision, correct instance, usable entry point and required seed or auth state>`.
- If a precondition fails, record the attempted check and what blocked it. Reset the test instance or fix the guide before using it again.

## Feature Map

### `<User-visible journey>`

- **Reach it** via `<path from a known starting state>`.
- **Drive it** with `<reusable harness command or ordered controls and inputs>`. Describe how the fixture triggers each expected failure.
- **Observe it** at each step. Give the expected user-visible result and an independent check of any relevant committed state or external effect. For retries, capture the first outcome, the retry, and the final effect count. For dry-runs or safe modes, observe skipped side effects (files, network, refs) directly rather than trusting the flag name.
- **Known prerequisites or gaps** `<state needed, unsupported cases, or manual checks>`.

## Evidence

- Record the tested revision, exact commands, scenario, expected and observed results, and verdict.
- Save the action and result evidence under `<artifact directory outside disposable state>`. Use screenshots, request records or durable-state queries where they prove the contract. Leave sensitive production data out of the fixture and artifacts.
- Mark the guide verified only after one mapped journey passes from launch through cleanup. List any checks that could not run.

## Cleanup and Maintenance

- Stop `<specific process or instance started by the guide>` and remove `<disposable test state>`. Confirm `<evidence files>` remain readable.
- Rerun an affected journey when its entry point, fixture or expected behavior changes. If the product regresses, preserve the failing assertion and report what the run observed.
