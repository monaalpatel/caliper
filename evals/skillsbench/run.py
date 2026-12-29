#!/usr/bin/env python3
"""Run matched, isolated Codex skill evaluations on synthetic local tasks."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from time import monotonic

from cases import CASES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARMS = ("no-skill", "current", "updated")
COMMON = [
    "--disable", "plugins", "--disable", "hooks", "--disable", "multi_agent",
    "--disable", "multi_agent_v2", "-c", "skills.bundled.enabled=false",
    "-c", 'approval_policy="never"', "-c", 'web_search="disabled"',
    "-c", 'model_reasoning_effort="low"',
]


def run(command: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                          check=False, stdin=subprocess.DEVNULL)


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)
    elif isinstance(value, dict):
        for child in value.values():
            yield from strings(child)


def catalog(cwd: Path, config: list[str], model: str) -> dict[str, Path]:
    result = run(["codex", *COMMON, *config, "-c", f"model={json.dumps(model)}",
                  "debug", "prompt-input", "Inventory check"], cwd, 35)
    if result.returncode:
        raise RuntimeError(f"Codex skill inventory unavailable: {result.stderr.strip()}")
    skills = {}
    for block in strings(json.loads(result.stdout)):
        roots = dict(re.findall(r"^- \x60(r\d+)\x60 = \x60([^\x60]+)\x60$", block, re.M))
        for name, path in re.findall(r"^- ([\w-]+): [^\n]*\(file: ([^\n)]+/SKILL\.md)\)$", block, re.M):
            prefix, tail = path.split("/", 1)
            resolved = Path(roots[prefix], tail) if prefix in roots else Path(path)
            if name in skills or not resolved.is_absolute() or not resolved.is_file():
                raise RuntimeError(f"Cannot uniquely resolve catalog entry {name}.")
            skills[name] = resolved.resolve()
    return skills


def disable_ambient_skills(ambient: dict[str, Path]) -> list[str]:
    if not ambient:
        return []
    entries = ", ".join(f"{{path = {json.dumps(str(path), ensure_ascii=False)}, enabled = false}}"
                        for path in ambient.values())
    return ["-c", f"skills.config=[{entries}]"]


def materialize_current(revision: str, path: Path) -> None:
    archive = subprocess.run(["git", "archive", revision, "skills"], cwd=ROOT,
                             capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as files:
        files.extractall(path, filter="data")


def install_skills(snapshot: Path, workspace: Path) -> set[str]:
    target = workspace / ".agents" / "skills"
    shutil.copytree(snapshot, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return {path.parent.name for path in target.rglob("SKILL.md")}


def fingerprint(path: Path) -> str:
    digest = hashlib.sha256()
    for file in sorted(path.rglob("*")):
        if file.is_file() and "__pycache__" not in file.parts and file.suffix != ".pyc":
            digest.update(str(file.relative_to(path)).encode() + b"\0" + file.read_bytes() + b"\0")
    return digest.hexdigest()


def completed_commands(events: list[dict]) -> list[dict]:
    return [
        event["item"] for event in events
        if event.get("type") == "item.completed" and
        event.get("item", {}).get("type") == "command_execution" and
        event["item"].get("status") == "completed" and event["item"].get("exit_code") == 0
    ]


def observed_reads(commands: list[dict], available: set[str]) -> set[str]:
    reads = set()
    for item in commands:
        command = item.get("command", "")
        output = item.get("aggregated_output", "")
        for name in available:
            if f"{name}/SKILL.md" in command and re.search(rf"^name:\s*{re.escape(name)}\s*$", output, re.M):
                reads.add(name)
    return reads


def log_events(path: Path, output: str) -> list[dict]:
    path.write_text(output, encoding="utf-8")
    return [json.loads(line) for line in output.splitlines() if line.startswith("{")]


def grade_trial(task: str, arm: str, available: set[str], events: list[dict]) -> dict:
    case = CASES[task]
    commands = completed_commands(events)
    reads = observed_reads(commands, available)
    expected = case["skill"] if arm != "no-skill" else None
    if arm == "no-skill":
        activation = None
    elif expected:
        activation = expected in reads
    else:
        activation = not reads
    messages = [event["item"]["text"] for event in events
                if event.get("type") == "item.completed" and
                event.get("item", {}).get("type") == "agent_message"]
    try:
        answer = json.loads(messages[-1])
    except (IndexError, ValueError):
        answer = {}
    checks = case["grade"](answer if isinstance(answer, dict) else {}, commands)
    return {"activation_pass": activation, "expected_skill": expected,
            "observed_skill_reads": sorted(reads), "checks": checks, "task_pass": all(checks.values())}


def evaluate_trial(task, arm, repeat, snapshots, flags, args, evidence, prefix) -> dict:
    name = f"{repeat:02d}-{task}-{arm}"
    with TemporaryDirectory(prefix=prefix) as scratch:
        cwd = Path(scratch)
        shutil.copyfile(HERE / "fixtures" / CASES[task]["fixture"], cwd / CASES[task]["fixture"])
        expected = install_skills(snapshots[arm], cwd) if arm in snapshots else set()
        inventory = catalog(cwd, flags, args.model)
        if set(inventory) != expected or any(not path.is_relative_to(cwd) for path in inventory.values()):
            raise RuntimeError(f"Uncontrolled skill catalog for {name}: {sorted(inventory)}")

        prompt = CASES[task]["prompt"] + (
            "\nWork only in this synthetic workspace with its supplied files and project guidance. "
            "Do not edit files, browse, delegate, or read other workspaces."
        )
        start = monotonic()
        try:
            result = run(
                ["codex", "exec", "--ignore-user-config", "--ignore-rules", "--ephemeral",
                 "--skip-git-repo-check", "--sandbox", "read-only", "--json",
                 "-m", args.model, *COMMON, *flags, prompt], cwd, args.timeout,
            )
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else exc.stdout
            (evidence / f"{name}.jsonl").write_text(stdout or "", encoding="utf-8")
            return {"task": task, "arm": arm, "repeat": repeat, "available_skills": sorted(inventory),
                    "error": "runner timed out"}
        events = log_events(evidence / f"{name}.jsonl", result.stdout)
        row = {"task": task, "arm": arm, "repeat": repeat, "available_skills": sorted(inventory),
               "elapsed_seconds": round(monotonic() - start, 2)}
        completed = next((event for event in reversed(events) if event.get("type") == "turn.completed"), None)
        if result.returncode or completed is None:
            (evidence / f"{name}.stderr").write_text(result.stderr, encoding="utf-8")
            failure = next((event for event in reversed(events) if event.get("type") == "turn.failed"), {})
            error = failure.get("error", {}).get("message") or f"runner did not complete (exit {result.returncode})"
            return {**row, "error": error}
        return {**row, "usage": completed.get("usage"), **grade_trial(task, arm, expected, events)}


def summarize(rows: list[dict]) -> dict:
    return {
        arm: {
            "attempted": len(arm_rows),
            "completed": sum("error" not in row for row in arm_rows),
            "task_pass": sum(bool(row.get("task_pass")) for row in arm_rows),
            "positive_activation": sum(row.get("activation_pass") is True and
                                       row.get("expected_skill") is not None for row in arm_rows),
            "negative_activation": sum(row.get("activation_pass") is True and
                                       row.get("expected_skill") is None for row in arm_rows),
        }
        for arm in ARMS
        for arm_rows in [[row for row in rows if row["arm"] == arm]]
    }


def summarize_matched(rows: list[dict]) -> dict:
    groups: dict[tuple[int, str], dict[str, dict]] = {}
    for row in rows:
        group = groups.setdefault((row["repeat"], row["task"]), {})
        arm = row["arm"]
        if arm not in ARMS or arm in group:
            raise ValueError(f"Unexpected or duplicate arm {arm!r} for {row['task']} repeat {row['repeat']}.")
        group[arm] = row

    matched = []
    excluded = []
    for (repeat, task), group in sorted(groups.items()):
        incomplete = [arm for arm in ARMS if arm not in group or "error" in group[arm]]
        if incomplete:
            excluded.append({"repeat": repeat, "task": task, "incomplete_arms": incomplete})
        else:
            matched.extend(group.values())

    scores = summarize(matched)
    for arm, score in scores.items():
        eligible = [row for row in matched if row["arm"] == arm and row["activation_pass"] is not None]
        score["positive_trials"] = sum(row["expected_skill"] is not None for row in eligible)
        score["negative_trials"] = sum(row["expected_skill"] is None for row in eligible)
    return {"matched_groups": len(matched) // len(ARMS), "excluded_groups": excluded, "arms": scores}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", help="Git revision for the current Caliper arm")
    parser.add_argument("--model", help="One Codex model used for every arm")
    parser.add_argument("--out", type=Path, help="New evidence directory")
    parser.add_argument("--summarize-report", type=Path, help="Compare completed groups in a saved report offline")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=90)
    args = parser.parse_args()
    if args.summarize_report:
        report = json.loads(args.summarize_report.read_text(encoding="utf-8"))
        print(json.dumps(summarize_matched(report["trials"]), indent=2))
        return 0
    if not (args.baseline and args.model and args.out):
        parser.error("running trials requires --baseline, --model and --out")
    if min(args.repeats, args.jobs, args.timeout) < 1:
        parser.error("repeats, jobs and timeout must be positive")
    revision = subprocess.check_output(["git", "rev-parse", args.baseline + "^{commit}"],
                                       cwd=ROOT, text=True).strip()
    args.out.mkdir(parents=True)
    version = subprocess.check_output(["codex", "--version"], text=True).strip()
    rows = []
    with TemporaryDirectory(prefix="caliper-benchmark-") as directory:
        sandbox = Path(directory)
        current, candidate = sandbox / "baseline", sandbox / "candidate"
        materialize_current(revision, current)
        shutil.copytree(ROOT / "skills", candidate, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        snapshots = {"current": current / "skills", "updated": candidate}
        hashes = {arm: fingerprint(path) for arm, path in snapshots.items()}
        if len(set(hashes.values())) != len(hashes):
            parser.error("the current and updated skill trees are identical")
        flags = disable_ambient_skills(catalog(sandbox, [], args.model))
        trials = []
        for repeat in range(1, args.repeats + 1):
            for position, task in enumerate(CASES):
                offset = (position + repeat - 1) % len(ARMS)
                trials.extend((task, arm, repeat) for arm in ARMS[offset:] + ARMS[:offset])
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = [
                pool.submit(evaluate_trial, task, arm, repeat, snapshots, flags, args, args.out,
                            "caliper-trial-") for task, arm, repeat in trials
            ]
            for future in futures:
                row = future.result()
                rows.append(row)
                print(row["task"], row["arm"], row.get("error", row.get("task_pass")), flush=True)
    report = {"model": args.model, "runner": version, "baseline": revision, "skill_tree_sha256": hashes,
              "repeats": args.repeats, "summary": summarize(rows),
              "matched": summarize_matched(rows), "trials": rows}
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"summary": report["summary"], "matched": report["matched"]}, indent=2))
    return int(any("error" in row for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
