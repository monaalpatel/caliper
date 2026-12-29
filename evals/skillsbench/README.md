# Caliper Skill Evaluation

This SkillsBench-style pilot compares the same synthetic tasks in three fresh Codex environments. The task prompts contain no skill names. The current arm installs the specified Git revision, the updated arm snapshots the working skill tree, and the no-skill arm has an empty discovered catalog. Project skill installation uses the standard local skill folder. The runner inventories each workspace, disables ambient skill paths and bundled skills for the trial, and uses a read-only, ephemeral CLI session.

```sh
python3 evals/skillsbench/run.py \
  --baseline 89da4b1a66bf5bd4ba7d525b2982033228e077c1 \
  --model gpt-5.6-luna --repeats 2 --jobs 3 --out /tmp/caliper-skill-eval
```

Use Python 3.12 and a recent authenticated Codex CLI with `debug prompt-input` and JSONL execution. The runner creates a new evidence directory. It records the CLI version, requested model, baseline SHA, skill-tree fingerprints, catalog, token usage, per-check grades and JSONL traces. Trial workspaces contain synthetic inputs and the selected skills. Automated graders stay with the benchmark runner.

The layout trace checks the computed session window and contributors. The delayed-delivery case checks result counts and successful execution of the fixture's CLI. The ordinary inventory task is a negative activation control. Activation is based on completed skill-file reads visible in the Codex command trace. A missing read is scored as missed activation for a positive case. The no-skill arm has no applicable activation score.

For fast grader checks without a model call, run `python3 -m unittest discover -s evals/skillsbench -p test_harness.py`. The model runner returns a nonzero exit on incomplete trials. It reports attempted trials and a matched comparison that excludes the entire task-and-repeat group if any arm is incomplete. Rebuild that comparison offline with `python3 evals/skillsbench/run.py --summarize-report /path/to/report.json`.

Use [SkillsBench](https://github.com/benchflow-ai/skillsbench) for the broader published benchmark. This pilot covers Caliper's layout-trace and delayed-work routes. Small samples and a single Codex model support reporting observed outcomes, with limited generalization to other tasks or hosts.
