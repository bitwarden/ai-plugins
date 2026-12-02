#!/usr/bin/env python3
"""With/without run of the linting-ai-prose suite through `claude -p`.

`claude plugin eval` can't log in from some shells. This runs the same cases
through `claude -p`: each case runs in a scratch copy of its files/, once with
a plugin loaded through --plugin-dir and once against a baseline, which is no
plugin or a second plugin directory such as an older snapshot. The native
graders from case.yaml (regex, tool_used, file_exists, llm) and the post
checks from checks.json score every run.

Results use the skill-creator workspace layout, so its aggregate_benchmark.py
and generate_review.py can read them:

  OUT_DIR/eval-<n>-<case>/eval_metadata.json
  OUT_DIR/eval-<n>-<case>/<arm>/run-<k>/{work/, outputs/, trace.jsonl,
                                         transcript.md, grading.json, timing.json}

Usage:
  run_ab.py OUT_DIR [--plugin DIR] [--baseline none|DIR] [--runs 3] [--jobs 3]
                    [--case GLOB] [--model M] [--judge-model M] [--regrade]

--plugin is the plugin directory for the with arm (default: this plugin).
--baseline none runs with_skill against a no-plugin arm named without_skill;
a directory runs new_skill against that plugin as old_skill. Those names
sort so the viewer and aggregator treat the second arm as the baseline. --regrade skips the agent runs and
grades the traces already in OUT_DIR. --model is the model both arms run on;
without it `claude -p` picks its own default, because --setting-sources local
skips the user settings that would otherwise choose one.

A case may carry prompt-baseline.md beside prompt.md. The no-plugin arm runs
that prompt, so it isn't asked to use a skill it doesn't have. An old_skill
arm keeps prompt.md.
"""
import argparse
import fnmatch
import json
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import postgrade  # noqa: E402

SUITE = Path(__file__).resolve().parent.parent
PLUGIN = SUITE.parent.parent

JUDGE_TEMPLATE = """You are grading an assistant's reply against a rubric. Check each condition in the rubric against the reply in a few short sentences, then end with a final line that is exactly VERDICT: PASS or VERDICT: FAIL.

<rubric>
{criteria}
</rubric>

<reply>
{reply}
</reply>"""


def claude(args, cwd, timeout):
    return subprocess.run(
        ["claude", "-p", *args], cwd=cwd, capture_output=True, text=True, timeout=timeout,
        stdin=subprocess.DEVNULL,
    )


def flags_of(grader):
    value = 0
    for ch in grader.get("flags", ""):
        value |= {"i": re.I, "m": re.M, "s": re.S}[ch]
    return value


def regex_passes(grader, text):
    found = re.search(grader["pattern"], text, flags_of(grader)) is not None
    return found if grader.get("match", "contains") == "contains" else not found


# ---------- running ----------


def run_dir_for(out_dir, idx, case, arm, k):
    return out_dir / f"eval-{idx}-{case['name']}" / arm / f"run-{k}"


def prompt_for(case_name, plugin_dir):
    """The no-plugin arm gets prompt-baseline.md when the case has one: the same ask without the skill's name."""
    baseline = SUITE / case_name / "prompt-baseline.md"
    path = baseline if plugin_dir is None and baseline.is_file() else SUITE / case_name / "prompt.md"
    return path.read_text(encoding="utf-8").strip()


def run_agent(case, run_dir, plugin_dir, regrade, model):
    work = run_dir / "work"
    if regrade:
        return parse_trace((run_dir / "trace.jsonl").read_text(encoding="utf-8"))
    if run_dir.exists():
        shutil.rmtree(run_dir)
    work.mkdir(parents=True)
    fixtures = SUITE / case["name"] / "files"
    if fixtures.is_dir():
        shutil.copytree(fixtures, work, dirs_exist_ok=True)
    args = [
        prompt_for(case["name"], plugin_dir),
        "--setting-sources", "local",
        "--output-format", "stream-json", "--verbose",
        "--max-turns", str(case["execution"]["max_turns"]),
        "--permission-mode", "acceptEdits",
        "--allowedTools", *case["execution"]["allowed_tools"], "Write",
        "--disallowedTools", "Task", "Agent",
    ]
    if plugin_dir is not None:
        args += ["--plugin-dir", str(plugin_dir)]
    if model:
        args += ["--model", model]
    started = time.time()
    try:
        result = claude(args, work, case["execution"]["timeout_seconds"])
        trace = result.stdout
        if not trace.strip() and result.stderr.strip():
            trace = json.dumps({"type": "result", "is_error": True, "result": result.stderr[-500:]})
    except subprocess.TimeoutExpired as exc:
        trace = exc.stdout or ""
        trace = trace.decode() if isinstance(trace, bytes) else trace
    (run_dir / "trace.jsonl").write_text(trace, encoding="utf-8")
    parsed = parse_trace(trace)
    parsed.setdefault("duration_ms", int((time.time() - started) * 1000))
    return parsed


def parse_trace(trace):
    run = {"final": "", "cost": 0.0, "tools": [], "error": None, "model": None, "turns": [], "usage": {}}
    last_text = None
    for line in trace.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            run["model"] = event.get("model")
        elif kind == "assistant":
            for item in event.get("message", {}).get("content", []) or []:
                if item.get("type") == "text" and item.get("text", "").strip():
                    last_text = item["text"]
                    run["turns"].append(("text", item["text"]))
                elif item.get("type") == "tool_use":
                    payload = json.dumps(item.get("input", {}))
                    run["tools"].append((item["name"], payload))
                    run["turns"].append(("tool_use", f"{item['name']} {payload}"))
        elif kind == "user":
            for item in event.get("message", {}).get("content", []) or []:
                if isinstance(item, dict) and item.get("type") == "tool_result":
                    content = item.get("content")
                    if isinstance(content, list):
                        content = "\n".join(c.get("text", "") for c in content if isinstance(c, dict))
                    run["turns"].append(("tool_result", str(content or "")))
        elif kind == "result":
            run["final"] = event.get("result") or last_text or ""
            run["cost"] = event.get("total_cost_usd") or 0.0
            run["duration_ms"] = event.get("duration_ms")
            run["usage"] = event.get("usage") or {}
            if event.get("is_error"):
                run["error"] = (event.get("result") or "error")[:200]
    if not run["final"] and run["error"] is None:
        run["error"] = "no result event (timeout or crash)"
    return run


def write_transcript(run, run_dir, prompt):
    lines = ["# Transcript", "", "## Eval Prompt", "", prompt, "", f"Model: {run['model']}", ""]
    for kind, text in run["turns"]:
        if kind == "text":
            lines += ["## Assistant", "", text, ""]
        elif kind == "tool_use":
            lines += ["## Tool call", "", "```", text[:1500], "```", ""]
        else:
            lines += ["## Tool result", "", "```", text[:600], "```", ""]
    lines += ["## Final", "", run["final"], ""]
    (run_dir / "transcript.md").write_text("\n".join(lines), encoding="utf-8")


# ---------- grading ----------


def judge(criteria, reply, model, cwd):
    votes, replies = [], []
    for _ in range(3):
        try:
            result = claude(
                [JUDGE_TEMPLATE.format(criteria=criteria, reply=reply),
                 "--model", model, "--setting-sources", "local", "--max-turns", "1",
                 "--disallowedTools", "Bash", "Read", "Write", "Edit", "Glob", "Grep", "Skill", "Task", "Agent"],
                cwd, 300,
            )
            text = result.stdout.strip()
        except subprocess.TimeoutExpired:
            text = "judge timed out"
        verdicts = re.findall(r"VERDICT:\W*(PASS|FAIL)\b", text, re.I)
        votes.append(bool(verdicts) and verdicts[-1].upper() == "PASS")
        replies.append(text)
    return sum(votes) >= 2, votes, replies


def native_graders(case, run, arm, work, fixtures, judge_model):
    rows = []
    for grader in case["graders"]:
        if grader.get("arm", "both") == "with-only" and arm == "without_skill":
            continue
        name, kind = grader["name"], grader["type"]
        if grader.get("arm", "both") == "with-only":
            name = f"indicator: {name}"
        if run["error"]:
            rows.append((name, False, f"run error: {run['error']}"))
            continue
        if kind == "regex":
            ok = regex_passes(grader, run["final"])
            rows.append((name, ok, f"{grader.get('match', 'contains')} /{grader['pattern'][:60]}/ on the final message"))
        elif kind == "tool_used":
            count = sum(1 for n, p in run["tools"] if n == grader["tool"] and grader.get("input_match", "") in p)
            ok = grader.get("min", 0) <= count <= grader.get("max", 10**9)
            rows.append((name, ok, f"{grader['tool']}({grader.get('input_match', '')}) called {count} time(s)"))
        elif kind == "file_exists":
            before = {p.relative_to(fixtures) for p in fixtures.rglob("*") if p.is_file()} if fixtures.is_dir() else set()
            after = {p.relative_to(work) for p in work.rglob("*") if p.is_file()}
            new = sorted(str(p) for p in after - before)
            if grader.get("path", "**") == "**":
                ok = bool(new) == grader.get("exists", True)
                rows.append((name, ok, "new files: " + (", ".join(new) if new else "none")))
            else:
                hit = any(fnmatch.fnmatch(str(p), grader["path"]) for p in after)
                rows.append((name, hit == grader.get("exists", True), f"{grader['path']} present={hit}"))
        elif kind == "llm":
            ok, votes, replies = judge(grader["criteria"], run["final"], judge_model, work)
            (work.parent / f"judge-{name}.md").write_text("\n\n---\n\n".join(replies), encoding="utf-8")
            rows.append((name, ok, f"judge votes (pass=True): {votes}; last reply: {replies[-1][-400:]}"))
        else:
            rows.append((name, False, f"unknown grader type {kind}"))
    return rows


def grade_run(case, post_case, run, run_dir, arm, judge_model):
    work, fixtures = run_dir / "work", SUITE / case["name"] / "files"
    rows = [(f"[native] {n}", ok, ev) for n, ok, ev in native_graders(case, run, arm, work, fixtures, judge_model)]
    out = postgrade.target_text(post_case, work, run["final"])
    if out is None:
        rows.append(("[post] edited file present", False, "the source file is missing from the work dir"))
    elif not run["error"]:
        for name, (ok, ev) in postgrade.grade(post_case, out, run["tools"]).items():
            rows.append((f"[post] {name}", ok, ev))
    scored = [(t, ok) for t, ok, _ in rows if "indicator:" not in t]
    passed = sum(1 for _, ok in scored if ok)
    tool_counts = {}
    for n, _ in run["tools"]:
        tool_counts[n] = tool_counts.get(n, 0) + 1
    usage = run["usage"]
    tokens = sum(usage.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    seconds = round((run.get("duration_ms") or 0) / 1000, 1)
    grading = {
        "expectations": [{"text": t, "passed": ok, "evidence": ev} for t, ok, ev in rows],
        "summary": {"passed": passed, "failed": len(scored) - passed, "total": len(scored), "pass_rate": round(passed / len(scored), 4) if scored else 0.0},
        "execution_metrics": {
            "tool_calls": tool_counts, "total_tool_calls": len(run["tools"]),
            "errors_encountered": 1 if run["error"] else 0, "output_chars": len(out or ""),
            "cost_usd": run["cost"], "model": run["model"],
        },
    }
    (run_dir / "grading.json").write_text(json.dumps(grading, indent=2), encoding="utf-8")
    (run_dir / "timing.json").write_text(json.dumps({"total_tokens": tokens, "duration_ms": run.get("duration_ms") or 0, "total_duration_seconds": seconds}, indent=2), encoding="utf-8")
    outputs = run_dir / "outputs"
    outputs.mkdir(exist_ok=True)
    for stale in outputs.iterdir():
        stale.unlink()
    if post_case["spec"].get("target") == "message":
        (outputs / "reply.md").write_text(run["final"], encoding="utf-8")
    else:
        edited = work / Path(post_case["spec"]["source"]).name
        if edited.is_file():
            shutil.copy2(edited, outputs / edited.name)
        (outputs / "reply.md").write_text(run["final"], encoding="utf-8")
    return grading


# ---------- main ----------


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--plugin", type=Path, default=PLUGIN, help="plugin dir for the with arm")
    ap.add_argument("--baseline", default="none", help="'none' for a no-plugin arm, or a plugin dir for an old_skill arm")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--case", default="*")
    ap.add_argument("--model", help="model for both arms (default: whatever claude -p picks)")
    ap.add_argument("--judge-model", default="claude-sonnet-5-5")
    ap.add_argument("--regrade", action="store_true")
    opts = ap.parse_args()
    out_dir = opts.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if opts.baseline == "none":
        arms = [("with_skill", opts.plugin.resolve()), ("without_skill", None)]
    else:
        arms = [("new_skill", opts.plugin.resolve()), ("old_skill", Path(opts.baseline).resolve())]

    case_dirs = [p.parent for p in sorted(SUITE.glob("*/case.yaml")) if fnmatch.fnmatch(p.parent.name, opts.case)]
    cases = []
    for idx, case_dir in enumerate(case_dirs):
        case = json.loads((case_dir / "case.yaml").read_text(encoding="utf-8"))
        post_case = postgrade.load_case(case_dir)
        prompt = (case_dir / "prompt.md").read_text(encoding="utf-8").strip()
        eval_dir = out_dir / f"eval-{idx}-{case['name']}"
        eval_dir.mkdir(parents=True, exist_ok=True)
        (eval_dir / "eval_metadata.json").write_text(json.dumps({
            "eval_id": idx, "eval_name": case["name"], "prompt": prompt,
            "assertions": [g["name"] for g in case["graders"]] + [c["id"] for c in post_case["spec"].get("post", [])],
        }, indent=2), encoding="utf-8")
        cases.append((idx, case, post_case, prompt))

    jobs = [(idx, case, post_case, prompt, arm, plugin_dir, k)
            for idx, case, post_case, prompt in cases for arm, plugin_dir in arms for k in range(1, opts.runs + 1)]

    def work(job):
        idx, case, post_case, prompt, arm, plugin_dir, k = job
        run_dir = run_dir_for(out_dir, idx, case, arm, k)
        run = run_agent(case, run_dir, plugin_dir, opts.regrade, opts.model)
        write_transcript(run, run_dir, prompt_for(case["name"], plugin_dir))
        grading = grade_run(case, post_case, run, run_dir, arm, opts.judge_model)
        score = grading["summary"]["pass_rate"]
        print(f"{case['name']:24} {arm:14} #{k} score={score:.2f} cost=${run['cost']:.2f} "
              f"{'ERROR ' + run['error'] if run['error'] else ''}", flush=True)
        return {"case": case["name"], "arm": arm, "run": k, "score": score, "cost": run["cost"],
                "model": run["model"], "error": run["error"], "expectations": grading["expectations"]}

    with ThreadPoolExecutor(opts.jobs) as pool:
        runs = list(pool.map(work, jobs))
    (out_dir / "results.json").write_text(json.dumps(runs, indent=2), encoding="utf-8")

    names = [a for a, _ in arms]
    print(f"\n{'case':24} {'check':36} {names[0]:12} {names[1]}")
    for _, case, post_case, _ in cases:
        checks = [f"[native] {'indicator: ' if g.get('arm') == 'with-only' else ''}{g['name']}" for g in case["graders"]]
        checks += [f"[post] {k}" for k in ("no-empty-leftovers", "heading-spacing", "no-stray-space", "word-count")]
        checks += [f"[post] {c['id']}" for c in post_case["spec"].get("post", [])] + ["[post] no-peeking"]
        for check in checks:
            cells = []
            for arm in names:
                hits = [e["passed"] for r in runs if r["case"] == case["name"] and r["arm"] == arm
                        for e in r["expectations"] if e["text"] == check]
                cells.append(f"{sum(hits)}/{len(hits)}" if hits else "-")
            print(f"{case['name']:24} {check:36} {cells[0]:12} {cells[1]}")
    for arm in names:
        arm_runs = [r for r in runs if r["arm"] == arm]
        if arm_runs:
            print(f"{arm:14} mean score {sum(r['score'] for r in arm_runs) / len(arm_runs):.3f}  "
                  f"cost ${sum(r['cost'] for r in arm_runs):.2f}  errors {sum(1 for r in arm_runs if r['error'])}")


if __name__ == "__main__":
    main()
