#!/usr/bin/env python3
"""Run each behavior-eval case's prompt through `claude -p` and save the trace.

For each run, writes trace.jsonl, stderr.txt, final.txt and created/ under
<out-dir>/<case>/run-<n>/, plus <out-dir>/summary.json. Scores the regex
graders against final.txt; llm graders are scored by hand.
"""

# cspell:ignore killpg keepends
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

CASES_DIR = Path(__file__).resolve().parent
PLUGIN_DIR = CASES_DIR.parents[1]


def _terminate(process) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
    except ProcessLookupError:
        pass


def prompt_body(prompt_path: Path) -> str:
    text = prompt_path.read_text()
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text.strip()
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "".join(lines[i + 1:]).strip()
    raise ValueError(f"{prompt_path}: settings block has no closing ---")


def prompt_tools(prompt_path: Path) -> list:
    """Read the block-list allowed_tools from the prompt's settings block.
    Exits when it is missing or empty, so a run never gets a wider grant."""
    lines = prompt_path.read_text().splitlines()
    if not lines or lines[0].strip() != "---":
        sys.exit(f"{prompt_path}: no settings block, so no allowed_tools")
    tools = None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if tools is None:
            if line.startswith("allowed_tools:"):
                if line.split(":", 1)[1].strip():
                    sys.exit(f"{prompt_path}: allowed_tools must be a block list")
                tools = []
            continue
        item = line.strip()
        if item.startswith("- "):
            tools.append(item[2:].strip().strip('"').strip("'"))
        elif item:
            break
    if not tools:
        sys.exit(f"{prompt_path}: allowed_tools is missing or empty")
    return tools


def prompt_setting(prompt_path: Path, key: str) -> int:
    """Read a number such as max_turns from the prompt's settings block."""
    for line in prompt_path.read_text().splitlines()[1:]:
        if line.strip() == "---":
            break
        if line.startswith(key + ":"):
            return int(line.split(":", 1)[1])
    sys.exit(f"{prompt_path}: {key} is missing")


def input_paths(files_dir: Path) -> set:
    if not files_dir.is_dir():
        return set()
    return {p.relative_to(files_dir) for p in files_dir.rglob("*") if p.is_file()}


def final_text(trace_path: Path) -> str:
    result_text = None
    last_assistant = None
    for line in trace_path.read_text(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result" and isinstance(event.get("result"), str):
            result_text = event["result"]
        elif event.get("type") == "assistant":
            texts = [c.get("text", "") for c in event.get("message", {}).get("content", [])
                     if c.get("type") == "text"]
            if any(texts):
                last_assistant = "".join(texts)
    return result_text if result_text is not None else (last_assistant or "")


def regex_scores(graders_dir: Path, text: str) -> dict:
    """Score each `type: regex` grader (match contains or not_contains) on text."""
    scores = {}
    for path in sorted(graders_dir.glob("*.md")):
        lines = path.read_text().split("---")[1].strip().splitlines()
        meta = dict(line.split(":", 1) for line in lines)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        if meta.get("type") != "regex":
            continue
        pattern = meta["pattern"]
        if pattern.startswith("'"):
            pattern = pattern[1:-1].replace("''", "'")
        elif pattern.startswith('"'):
            pattern = pattern[1:-1]
        flags = 0
        for f in meta.get("flags", "").strip('"'):
            flags |= {"i": re.I, "m": re.M, "s": re.S}[f]
        found = re.search(pattern, text, flags) is not None
        scores[path.stem] = found if meta["match"] == "contains" else not found
    return scores


def run_once(prompt: str, files_dir: Path, run_dir: Path, args) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    trace_path = run_dir / "trace.jsonl"
    work = Path(tempfile.mkdtemp(prefix="behavior-eval-"))
    try:
        if files_dir.is_dir():
            shutil.copytree(files_dir, work, dirs_exist_ok=True)
        inputs = input_paths(files_dir)
        cmd = [
            "claude",
            "-p", prompt,
            "--output-format", "stream-json",
            "--verbose",
            "--model", args.model,
            "--plugin-dir", args.plugin_dir,
            # A headless run cannot answer a permission prompt.
            "--permission-mode", "dontAsk",
            "--allowedTools", *args.tools,
            "--max-turns", str(args.max_turns),
            # Leaves out user settings, personal skills, installed plugins and
            # the user CLAUDE.md. --plugin-dir still loads the plugin.
            "--setting-sources", "project,local",
        ]
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        start = time.time()
        timed_out = False
        with open(trace_path, "wb") as out, open(run_dir / "stderr.txt", "wb") as err:
            process = subprocess.Popen(
                cmd, cwd=work, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                env=env, start_new_session=True,
            )
            try:
                process.wait(timeout=args.case_timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
            finally:
                _terminate(process)
        duration = round(time.time() - start, 1)

        (run_dir / "final.txt").write_text(final_text(trace_path))

        created = []
        for p in sorted(work.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(work)
            if rel in inputs:
                continue
            dest = run_dir / "created" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
            created.append(str(rel))

        return {
            "exit_code": None if timed_out else process.returncode,
            "duration_seconds": duration,
            "timed_out": timed_out,
            "timeout_seconds": args.case_timeout,
            "created_files": created,
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--plugin-dir", default=str(PLUGIN_DIR))
    parser.add_argument("--model", default="claude-opus-5-5")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--timeout", type=int,
                        help="Override each prompt.md timeout_seconds.")
    parser.add_argument("--case", help="Only run cases whose folder name contains this string.")
    args = parser.parse_args()

    args.plugin_dir = str(Path(args.plugin_dir).expanduser().resolve())
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    cases = sorted(d for d in CASES_DIR.iterdir() if (d / "prompt.md").is_file())
    if args.case:
        cases = [d for d in cases if args.case in d.name]
    if not cases:
        sys.exit(f"No cases with prompt.md found in {CASES_DIR}"
                 + (f" matching '{args.case}'" if args.case else ""))

    tools = {case.name: prompt_tools(case / "prompt.md") for case in cases}
    settings = {case.name: (prompt_setting(case / "prompt.md", "max_turns"),
                            args.timeout or prompt_setting(case / "prompt.md", "timeout_seconds"))
                for case in cases}

    summary = {
        "started": datetime.now().isoformat(timespec="seconds"),
        "model": args.model,
        "plugin_dir": args.plugin_dir,
        "runs_per_case": args.runs,
        "timeout_seconds": args.timeout,
        "cases": {},
    }
    summary_path = out_dir / "summary.json"

    for case in cases:
        prompt = prompt_body(case / "prompt.md")
        args.tools = tools[case.name]
        args.max_turns, args.case_timeout = settings[case.name]
        print(f"[{case.name}] allowedTools: {args.tools}", file=sys.stderr, flush=True)
        summary["cases"][case.name] = []
        for n in range(1, args.runs + 1):
            print(f"[{case.name}] run {n}/{args.runs} ...", file=sys.stderr, flush=True)
            result = run_once(prompt, case / "files", out_dir / case.name / f"run-{n}", args)
            result["run"] = n
            final = (out_dir / case.name / f"run-{n}" / "final.txt").read_text()
            result["regex_graders"] = regex_scores(case / "graders", final)
            summary["cases"][case.name].append(result)
            summary_path.write_text(json.dumps(summary, indent=2))
            status = "TIMEOUT" if result["timed_out"] else f"exit={result['exit_code']}"
            print(f"[{case.name}] run {n}: {status} in {result['duration_seconds']}s, "
                  f"created {len(result['created_files'])} file(s)", file=sys.stderr, flush=True)

    summary["finished"] = datetime.now().isoformat(timespec="seconds")
    summary_path.write_text(json.dumps(summary, indent=2))
    print(f"Results: {out_dir}", file=sys.stderr)


if __name__ == "__main__":
    main()
