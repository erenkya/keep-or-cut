#!/usr/bin/env python3
"""Run one eval task with Claude Code and score the answers. See README.md."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

EVALS = Path(__file__).resolve().parent
PLUGIN = EVALS.parent / "plugins" / "field-kit"
TOOLS = "Read,Grep,Glob,Skill"
TIMEOUT_SECONDS = 900


def endpoint_key(method, path):
    """Make endpoints comparable: `get /loans/{loan_id}/` equals `GET /loans/{id}`."""
    path = re.sub(r"\{[^}]*\}|:[A-Za-z_]\w*", "{}", path.strip().split("?")[0])
    return f"{method.strip().upper()} {path.rstrip('/') or '/'}"


def score(findings, expected):
    reported = {endpoint_key(f["method"], f["path"]) for f in findings}
    planted = {endpoint_key(e["method"], e["path"]) for e in expected}
    return {
        "found": sorted(reported & planted),
        "missed": sorted(planted - reported),
        "false_alarms": sorted(reported - planted),
    }


def build_command(claude, task, condition, model, budget):
    command = [
        claude, "-p", task["prompt"],
        "--model", model,
        "--output-format", "stream-json", "--verbose",
        "--json-schema", json.dumps(task["answer_schema"]),
        "--tools", TOOLS, "--allowedTools", TOOLS,
        "--setting-sources", "project",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--max-budget-usd", str(budget),
    ]
    if condition == "skill":
        command += ["--plugin-dir", str(PLUGIN)]
    return command


def parse_events(stdout):
    """Pull what we need from the event stream, without local paths or session ids."""
    run = {"error": None, "answer": None, "skills_used": []}
    finished = False
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            run["model"] = event.get("model")
            run["claude_code_version"] = event.get("claude_code_version")
            run["skills_available"] = event.get("skills", [])
            run["plugins"] = [p.get("name") for p in event.get("plugins", [])]
        elif kind == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    run["skills_used"].append(block.get("input", {}).get("skill"))
        elif kind == "result":
            finished = True
            usage = event.get("usage", {})
            run["turns"] = event.get("num_turns")
            run["seconds"] = round(event.get("duration_ms", 0) / 1000)
            run["cost_usd"] = event.get("total_cost_usd")
            run["tokens"] = {
                key: usage.get(key, 0)
                for key in ("input_tokens", "cache_creation_input_tokens",
                            "cache_read_input_tokens", "output_tokens")
            }
            run["answer"] = event.get("structured_output")
            if event.get("is_error") or event.get("subtype") != "success":
                run["error"] = event.get("result") or event.get("subtype")
            elif run["answer"] is None:
                run["error"] = "no structured answer"
    if not finished:
        run["error"] = "Claude Code stopped before returning a result"
    return run


def run_once(claude, task_dir, task, expected, condition, model, budget):
    with tempfile.TemporaryDirectory() as folder:
        workdir = Path(folder) / "project"
        shutil.copytree(task_dir / "fixture", workdir,
                        ignore=shutil.ignore_patterns("__pycache__"))
        try:
            done = subprocess.run(
                build_command(claude, task, condition, model, budget),
                cwd=workdir, stdin=subprocess.DEVNULL, capture_output=True,
                text=True, timeout=TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired:
            return {"error": f"timed out after {TIMEOUT_SECONDS} seconds", "score": None}
    run = parse_events(done.stdout)
    if run["error"] and "model" not in run:
        run["error"] += f": {done.stderr.strip()[-500:]}"
    loaded = "field-kit" in run.get("plugins", [])
    if not run["error"] and loaded != (condition == "skill"):
        run["error"] = f"wrong setup: field-kit loaded is {loaded} in the {condition} condition"
    run["score"] = None if run["error"] else score(run["answer"]["findings"], expected)
    return run


def describe(run, total):
    if run["error"]:
        return f"FAILED: {run['error']}"
    s = run["score"]
    used = any((name or "").startswith("field-kit:") for name in run["skills_used"])
    return (f"found {len(s['found'])}/{total}, false alarms {len(s['false_alarms'])}, "
            f"skill used: {'yes' if used else 'no'}, {run['seconds']}s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", help="folder name in evals/tasks")
    parser.add_argument("--condition", choices=["baseline", "skill"], required=True)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--model", default="claude-sonnet-5-6")
    parser.add_argument("--max-usd-per-run", type=float, default=2.0)
    args = parser.parse_args()

    task_dir = EVALS / "tasks" / args.task
    if not (task_dir / "task.json").is_file():
        sys.exit(f"error: no task called {args.task!r}")
    claude = shutil.which("claude")
    if not claude:
        sys.exit("error: the claude command was not found")
    task = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    expected = json.loads((task_dir / "expected.json").read_text(encoding="utf-8"))["problems"]

    runs = []
    for number in range(1, args.runs + 1):
        print(f"run {number}/{args.runs} ... ", end="", flush=True)
        run = run_once(claude, task_dir, task, expected,
                       args.condition, args.model, args.max_usd_per_run)
        runs.append(run)
        print(describe(run, len(expected)), flush=True)

    out = EVALS / "results" / args.task / f"{args.condition}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "task": args.task,
        "condition": args.condition,
        "requested_model": args.model,
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "planted_problems": len(expected),
        "runs": runs,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"saved {out.relative_to(EVALS.parent)}")
    if any(run["error"] for run in runs):
        sys.exit("error: at least one run failed, see the saved file")


if __name__ == "__main__":
    main()
