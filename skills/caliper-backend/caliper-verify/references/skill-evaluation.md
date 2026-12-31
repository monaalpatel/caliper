# Skill Evaluation

Use this when changing a routing description, a skill workflow, or a kit whose value depends on agent behavior.

1. Select representative positive tasks and adjacent tasks the skill should leave alone. Write the task prompt as a real request without naming the skill. Give each arm the same fixture, model, reasoning level, permissions and grading criteria.
2. Pin the current skill revision. Snapshot the updated skill, then run a no-skill control with the catalog empty. Start a fresh workspace and session each time. Check the visible catalog, keep graders outside trial workspaces, and alternate arm order across tasks or repeats.
3. Score skill activation from trace evidence of a skill load or successful read. A self-report is insufficient. Treat a relevant skill read as positive evidence and a skill read on an unrelated task as a false positive. State which observation the harness can see.
4. Score outcomes independently using observable results, execution evidence, artifacts, or a task-specific verifier. Keep tool failures and timeouts visible as incomplete trials and report the denominator. Report cases and differences directly. Treat a small evaluation as a pilot and use more tasks and repeated runs before generalizing.

See the [Caliper SkillsBench-style pilot](https://github.com/monaalpatel/caliper/blob/main/evals/skillsbench/README.md) for a local runner, synthetic fixtures and holdout graders.
