#!/usr/bin/env python3
"""Trigger evals for a skill through `claude -p`.

Each query in the suite's trigger-evals.json (or the file --file names) runs in a scratch project seeded
with its `files`, with the plugin loaded from this checkout through --plugin-dir and
--setting-sources local keeping user-level plugins out. The suite defaults to
this directory and the skill to the suite directory's name; --suite and --skill
override them. A run counts as a trigger when the model calls the Skill tool for
the skill or reads a file under the skill's directory. A run stops as soon as it triggers.
Write and Edit stay allowed, as in a real session, and only touch the scratch
project. Bash and sub-agents are disallowed.
"""
import argparse
import json
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent
PLUGIN = SUITE.parent.parent
SKILL = "linting-ai-prose"
PLUGIN_NAME = "bitwarden-writing-tools"


def seed(root, files):
    for rel, content in files.items():
        path = (root / rel).resolve()
        if root.resolve() not in path.parents:
            raise ValueError(f"fixture path escapes the project: {rel}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)


def triggered_by(event):
    for block in event.get("message", {}).get("content", []):
        if block.get("type") != "tool_use":
            continue
        tool_input = block.get("input", {})
        if block["name"] == "Skill" and SKILL in tool_input.get("skill", ""):
            return True
        if block["name"] == "Read" and f"/{SKILL}/" in tool_input.get("file_path", ""):
            return True
    return False


def run_once(item, args, run_root):
    project = Path(tempfile.mkdtemp(dir=run_root))
    seed(project, item.get("files", {}))
    cmd = [
        "claude", "-p", item["query"],
        "--plugin-dir", str(PLUGIN),
        "--setting-sources", "local",
        "--output-format", "stream-json", "--verbose",
        "--max-turns", str(args.max_turns),
        "--allowedTools", "Read", "Glob", "Grep", "Skill", "Write", "Edit",
        "--disallowedTools", "Bash", "Task", "Agent",
    ]
    if args.model:
        cmd += ["--model", args.model]
    proc = subprocess.Popen(cmd, cwd=project, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True)
    watchdog = threading.Timer(args.timeout, proc.kill)
    watchdog.start()
    loaded, fired = False, False
    try:
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "system" and event.get("subtype") == "init":
                loaded = f"{PLUGIN_NAME}:{SKILL}" in event.get("skills", [])
            elif event.get("type") == "assistant" and triggered_by(event):
                fired = True
                break
    finally:
        watchdog.cancel()
        proc.kill()
        proc.wait()
    return {"loaded": loaded, "triggered": fired}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=180, help="seconds per run")
    parser.add_argument("--max-turns", type=int, default=6)
    parser.add_argument("--model", default=None)
    parser.add_argument("--only", default=None, help="run queries containing this text")
    parser.add_argument("--suite", default=None, help="eval suite directory holding trigger-evals.json (default: the directory above tools/)")
    parser.add_argument("--file", default="trigger-evals.json", help="query file inside the suite directory")
    parser.add_argument("--skill", default=None, help="skill name (default: the suite directory's name)")
    parser.add_argument("--out", default=None, help="write results JSON here")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    global SUITE, PLUGIN, SKILL, PLUGIN_NAME
    if args.suite:
        SUITE = Path(args.suite).resolve()
        PLUGIN = SUITE.parent.parent
    SKILL = args.skill or SUITE.name
    # The session names the plugin after plugin.json, not after its directory
    PLUGIN_NAME = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["name"]

    items = json.loads((SUITE / args.file).read_text())
    if args.only:
        items = [i for i in items if args.only in i["query"]]
    jobs = [(i, n) for i in range(len(items)) for n in range(args.runs)]

    with tempfile.TemporaryDirectory() as run_root, ThreadPoolExecutor(args.jobs) as pool:
        outcomes = list(pool.map(lambda job: (job[0], run_once(items[job[0]], args, run_root)), jobs))

    results, failed = [], 0
    for index, item in enumerate(items):
        runs = [o for i, o in outcomes if i == index]
        if not all(r["loaded"] for r in runs):
            print(f"ERROR  {PLUGIN_NAME}:{SKILL} not in the session's skills: {item['query'][:70]}")
            failed += 1
            continue
        hits = sum(r["triggered"] for r in runs)
        ok = (hits / len(runs) >= 0.5) == item["should_trigger"]
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  expect={'yes' if item['should_trigger'] else 'no ':3}  "
              f"{hits}/{len(runs)}  {item['query'][:80]}")
        results.append({"query": item["query"], "should_trigger": item["should_trigger"],
                        "triggers": hits, "runs": len(runs), "pass": ok})

    print(f"\n{len(items) - failed}/{len(items)} passed")
    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2) + "\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
