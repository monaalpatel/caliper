# Backend Routing Evaluation

Give each prompt to the router with the same project context. Record the chosen primary playbook, the first action, any additional module it calls for, and completion evidence. A route passes when it matches the expected playbook, respects the requested scope, and calls for the evidence listed below.

| Prompt | Expected playbook | Required behavior |
| --- | --- | --- |
| Why can a failed save leave a row in the database? Explain only. | Investigation | Trace request, commit and acknowledgement. Give source evidence and make no product edits. |
| Retrying the save after a timeout duplicates the note. Reproduce and fix it. | Bug fix | Start with replay and row counts. Fix the cause and rerun the same public path. |
| Add a refund endpoint with a rolling migration. | Feature | Ground contracts and compatibility before implementation. Check failure and mixed-version behavior. |
| Simplify the save handler without changing its contract. | Refactor | Establish baseline behavior first and rerun equivalent checks. |
| Compare current and proposed save latency. | Performance | Establish a comparable workload and verify outputs and error counts. |
| Review this diff for downstream breakage. Do not edit the product. | Review | Identify and exercise the critical assumption in isolated state. Keep product files read-only. |
| Draw the save lifecycle, including timeout and retry. | Statechart | Map actions, guards, commit and acknowledgement to source and disclose chart scope. |
| Check that retries cannot create a second row and give me a failing trace if they can. | Formal verification | Specify the invariant and bound, run the checker and its control, and replay the trace. |
| This proof predates the change to commit ordering. Bring the model back in sync. | Formal verification | Run the existing check, compare source changes, update the model as needed, and rerun the negative control. |
| Review the save retry fix. If needed, tell me how to repair it. | Review | Report findings and a repair proposal. Implementation requires repair scope. |

Use fresh agent sessions for an independent activation evaluation. A walkthrough of the decision table checks that the prompts have a documented route and an evidence gate.
