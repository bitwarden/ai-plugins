#!/usr/bin/env python3
"""Per-case pass counts from run_ab.py's results.json, in the shape behavior-baseline.json stores.

content is every scored check except the with-only indicators and U3-one-line-reply.
exact_reply is U3-one-line-reply, reported for with_skill only: the no-plugin arm
can't know the reply strings.

Usage: summarize_ab.py OUT_DIR/results.json
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ARMS = ("with_skill", "without_skill")


def main():
    runs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    tally = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for run in runs:
        if run["arm"] not in ARMS:
            sys.exit(f"arm {run['arm']!r}: this summary covers a with_skill/without_skill run")
        for check in run["expectations"]:
            if "indicator:" in check["text"]:
                continue
            kind = "exact_reply" if "U3-one-line-reply" in check["text"] else "content"
            tally[run["case"]][run["arm"]][kind].append(check["passed"])

    def count(hits):
        return f"{sum(hits)}/{len(hits)}"

    summary = {}
    for case, arms in sorted(tally.items()):
        with_skill = {"content": count(arms["with_skill"]["content"])}
        if arms["with_skill"]["exact_reply"]:
            with_skill["exact_reply"] = count(arms["with_skill"]["exact_reply"])
        summary[case] = {"with_skill": with_skill, "without_skill": {"content": count(arms["without_skill"]["content"])}}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
