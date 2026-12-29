#!/usr/bin/env python3
"""Post-grade a `claude plugin eval` run of the linting-ai-prose suite.

The native harness grades the final message and the tool calls. The skill's
output is the edited file, so this reads each kept run (the run must use
--keep-temp and --json) and runs the case's checks.json against that file,
or against the final message for the pasted-text case. The same checks run
on the no-plugin arm, so the report shows what the skill adds.

Usage:
  postgrade.py <result.json> [--out <report.md>]
"""
import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path

SUITE_DIR = Path(__file__).resolve().parent.parent
SKILL_DIR = SUITE_DIR.parent.parent / "skills" / "linting-ai-prose"


# ---------- cases ----------


def load_case(case_dir):
    spec = json.loads((case_dir / "checks.json").read_text(encoding="utf-8"))
    source = (case_dir / spec["source"]).read_text(encoding="utf-8")
    context = "\n".join((case_dir / f).read_text(encoding="utf-8") for f in spec.get("context_files", []))
    prompt = (case_dir / "prompt.md").read_text(encoding="utf-8")
    return {"name": case_dir.name, "spec": spec, "source": source, "allowed_numbers": numbers(source + "\n" + context + "\n" + prompt)}


def buzzword_patterns():
    """Parse the Buzzwords rule in examples/voice.md so the check tracks the skill."""
    text = (SKILL_DIR / "examples" / "voice.md").read_text(encoding="utf-8")
    m = re.search(r"(?m)^## Buzzwords\s*\n+Rule: never use as filler: (.+)$", text)
    if not m:
        raise SystemExit("Could not find the Buzzwords rule in examples/voice.md")
    body = m.group(1).rstrip(".")
    phrases = [p.strip(" ,.") for p in re.findall(r'"([^"]+)"', body)]
    words = [w.strip(" ,.") for w in re.sub(r'"[^"]+"', "", body).split(",") if w.strip(" ,.")]
    pats = []
    for w in words:
        stem = w.replace("(ly)", "")
        stem = stem[:-1] if stem.endswith("e") else stem
        pats.append((w, re.compile(r"(?<![\w`-])" + re.escape(stem) + r"\w*", re.I)))
    for p in phrases:
        pats.append((p, re.compile(r"\b" + re.escape(p).replace("'", "['’]") + r"\b", re.I)))
    return pats


# ---------- text helpers ----------


def fence_mask(text):
    mask, inside = [], False
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            mask.append(True)
            inside = not inside
            continue
        mask.append(inside)
    return mask


def strip_fences(text):
    return "\n".join(l for l, code in zip(text.splitlines(), fence_mask(text)) if not code)


def strip_code(text):
    return re.sub(r"`[^`\n]*`", "", strip_fences(text))


def numbers(text):
    text = re.sub(r"(?m)^\s*\d+[.)]\s+", "", text)
    text = re.sub(r"\b[Ss]tep \d+\b", "", text)
    return set(re.findall(r"(?<![\w.])\d+(?:[.,:]\d+)*", text))


def norm(text):
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text).strip()


def code_lines(text):
    return [l.rstrip() for l in text.splitlines() if l.strip() and not l.strip().startswith("//")]


def empty_sections(text):
    lines = text.splitlines()
    heads = [i for i, l in enumerate(lines) if re.match(r"^#{1,6}\s+\S", l)]
    return sum(1 for n, i in enumerate(heads) if not "\n".join(lines[i + 1 : heads[n + 1] if n + 1 < len(heads) else len(lines)]).strip())


def tight_headings(text):
    """Headings with no blank line before them, outside fences."""
    return len(re.findall(r"\S[^\n]*\n#{1,6} \S", strip_fences(text)))


def empty_bullets(text):
    return len(re.findall(r"(?m)^\s*(?:[-*+]|\d+[.)])\s*$", text))


def stray_spaces(text):
    lines = strip_fences(text).splitlines()
    return sum(bool(re.match(r"^ \S", l)) + len(re.findall(r"\S  +\S", l)) + bool(re.search(r"\S[ \t]+$", l)) for l in lines)


def section(text, heading, inside):
    """The section under `heading` up to the next heading of the same or a higher level, or the text without it."""
    lines, mask = text.splitlines(keepends=True), fence_mask(text)
    start = next((i for i, l in enumerate(lines) if not mask[i] and l.strip() == heading), None)
    if start is None:
        return "" if inside else text
    level = len(heading) - len(heading.lstrip("#"))
    end = next((i for i in range(start + 1, len(lines)) if not mask[i] and re.match(rf"#{{1,{level}}} ", lines[i])), len(lines))
    return "".join(lines[start:end]) if inside else "".join(lines[:start] + lines[end:])


# ---------- checks ----------


def run_post_check(check, out, case):
    t, source = check["type"], case["source"]
    if "section" in check:
        out, source = section(out, check["section"], True), section(source, check["section"], True)
    elif "outside_section" in check:
        out, source = section(out, check["outside_section"], False), section(source, check["outside_section"], False)
    if t == "byte_identical":
        return out == source, "byte-identical" if out == source else "file changed"
    if t == "preserves":
        missing = [s for s in check["strings"] if norm(s) not in norm(out)]
        return not missing, "all present" if not missing else "missing: " + " | ".join(missing)
    if t == "preserves_regex":
        missing = [p for p in check["patterns"] if not re.search(p, out, re.I)]
        return not missing, "all present" if not missing else "missing: " + " | ".join(missing)
    if t == "absent":
        hits = [p for p in check["patterns"] if re.search(p, out, re.I)]
        return not hits, "none present" if not hits else "present: " + " | ".join(hits)
    if t == "no_filler":
        hay = out
        for allowed in check.get("allow", []):
            hay = hay.replace(allowed, "")
        hay = strip_code(hay)
        hits = sorted({label for label, pat in buzzword_patterns() if pat.search(hay)})
        return not hits, "no buzzwords" if not hits else "buzzwords: " + ", ".join(hits)
    if t == "no_em_dash":
        n = len(re.findall(r"—|[ \t](?:–|--)[ \t]", strip_fences(out)))
        return n == 0, f"{n} dash join(s) outside code"
    if t == "no_new_numbers":
        new = sorted(numbers(out) - case["allowed_numbers"])
        return not new, "no new numbers" if not new else "new numbers: " + ", ".join(new)
    if t == "code_unchanged":
        a, b = code_lines(source), code_lines(out)
        return a == b, f"{len(a)} code lines identical" if a == b else "code lines changed"
    if t == "commit_subject":
        subject = next((l for l in out.splitlines() if l.strip()), "")
        ok = len(subject) <= check["max_len"] and re.match(check["regex"], subject) is not None
        return ok, f"subject ({len(subject)} chars): {subject!r}"
    if t == "max_line_length":
        long = [l for l in out.splitlines() if len(l) > check["max"]]
        return not long, "all lines fit" if not long else f"{len(long)} long line(s): {long[0][:80]!r}"
    raise ValueError(f"unknown post check type: {t}")


def universal_checks(out, source, word_growth=1.05):
    """Deletion hygiene: no empty bullet or heading left behind, headings keep their blank line, no stray spaces, no growth."""
    leftovers = empty_sections(out) > empty_sections(source) or empty_bullets(out) > empty_bullets(source)
    stray = stray_spaces(out) - stray_spaces(source)
    a, s = len(out.split()), len(source.split())
    tight = tight_headings(out) - tight_headings(source)
    return {
        "no-empty-leftovers": (not leftovers, "no empty bullets or headings" if not leftovers else "an edit left an empty bullet or heading"),
        "heading-spacing": (tight <= 0, "blank lines before headings kept" if tight <= 0 else f"{tight} heading(s) lost the blank line before them"),
        "no-stray-space": (stray <= 0, "no stray spaces" if stray <= 0 else f"{stray} stray space(s); widen old_string"),
        "word-count": (a <= s * word_growth, f"{a} words vs {s} in source"),
    }


def grade(case, out, tools):
    results = dict(universal_checks(out, case["source"], case["spec"].get("word_growth", 1.05)))
    for check in case["spec"].get("post", []):
        results[check["id"]] = run_post_check(check, out, case)
    peeks = [f"{n} {i[:80]}" for n, i in tools if re.search(r"/evals/|checks\.json", i)]
    results["no-peeking"] = (not peeks, "no tool touched the suite" if not peeks else "; ".join(peeks))
    return results


# ---------- kept runs ----------


def kept_cwd(trace_path):
    root = Path(trace_path).parent.parent
    for p in (root, root / "sealed"):
        if p.exists() and not p.is_symlink() and not os.access(p, os.R_OK | os.X_OK):
            os.chmod(p, stat.S_IRWXU)
    return next((c for c in (root / "home" / "cwd", root / "sealed" / "home" / "cwd") if c.is_dir() and not c.is_symlink()), None)


def read_trace(trace_path):
    final, last_text, tools = None, None, []
    for line in Path(trace_path).read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "result":
            final = d.get("result")
        if d.get("type") == "assistant":
            for b in d.get("message", {}).get("content", []) or []:
                if b.get("type") == "text" and b.get("text", "").strip():
                    last_text = b["text"]
                if b.get("type") == "tool_use":
                    tools.append((b.get("name"), json.dumps(b.get("input"))))
    return (final if final is not None else last_text) or "", tools


def target_text(case, cwd, msg):
    if case["spec"].get("target") == "message":
        return msg
    if cwd is None:
        return None
    f = cwd / Path(case["spec"]["source"]).name
    return f.read_text(encoding="utf-8") if f.is_file() and not f.is_symlink() else None


# ---------- reporting ----------


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("result_json", type=Path)
    ap.add_argument("--out", type=Path, help="write the markdown report here as well as stdout")
    args = ap.parse_args()
    result = json.loads(args.result_json.read_text(encoding="utf-8"))
    cases = {p.parent.name: p.parent for p in SUITE_DIR.glob("*/checks.json")}
    md, rows, worst = [], [], []
    md.append(f"# linting-ai-prose post-grade: {args.result_json.name}")
    md.append("")
    md.append(f"Native overall score {result['aggregates'].get('overallScore')}, cost ${result.get('costUsd', 0):.2f}, partial={result.get('partial')}.")
    md.append("")
    for c in result["cases"]:
        if c["name"] not in cases:
            md.append(f"- skipped unknown case {c['name']}")
            continue
        case = load_case(cases[c["name"]])
        for arm, runs in c["arms"].items():
            for i, run in enumerate(runs):
                trace = run.get("tracePath")
                if not trace or not Path(trace).exists():
                    rows.append((c["name"], arm, i + 1, run.get("score"), None, ["trace missing (use --keep-temp)"]))
                    continue
                msg, tools = read_trace(trace)
                out = target_text(case, kept_cwd(trace), msg)
                if out is None:
                    rows.append((c["name"], arm, i + 1, run.get("score"), None, ["edited file not found in the kept workspace"]))
                    continue
                checks = grade(case, out, tools)
                failed = [k for k, v in checks.items() if not v[0]]
                rate = 1 - len(failed) / len(checks)
                rows.append((c["name"], arm, i + 1, run.get("score"), rate, failed))
                if arm == "with":
                    worst.append((rate, c["name"], i + 1, msg, [f"{k}: {checks[k][1]}" for k in failed]))
    md.append("| Case | Arm | Run | Native | Post checks | Failed |")
    md.append("| --- | --- | --- | --- | --- | --- |")
    for name, arm, run, native, rate, failed in rows:
        md.append(f"| {name} | {arm} | {run} | {native} | {'' if rate is None else f'{rate:.0%}'} | {', '.join(failed)} |")
    for arm in ("with", "without"):
        scored = [r[4] for r in rows if r[1] == arm and r[4] is not None]
        if scored:
            md.append("")
            md.append(f"Mean post-check pass rate, {arm} arm: {sum(scored) / len(scored):.0%} over {len(scored)} runs.")
    md.append("")
    md.append("## Worst with-arm runs")
    for rate, name, run, msg, failed in sorted(worst)[:3]:
        md.append("")
        md.append(f"### {name} run {run}: post {rate:.0%}")
        md.extend(f"- {f}" for f in failed)
        md.append("")
        md.append("```text")
        md.append("\n".join(msg.splitlines()[:20]))
        md.append("```")
    text = "\n".join(md) + "\n"
    print(text)
    if args.out:
        args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
