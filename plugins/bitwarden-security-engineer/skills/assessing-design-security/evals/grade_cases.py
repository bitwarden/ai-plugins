"""Grade an assessing-design-security eval run against an answer key.

Usage: python3 grade_cases.py <answer-key.json> <findings.md> <grading.json>

The answer key names the block heading the run writes per case, the fields
to read from each block, and the normalizer for each field. A case passes
when every field matches the key (or the key's "alt"), every "must_mention"
phrase appears in the block, every "must_have" field has content other than
"none", and no "must_not_mention" phrase appears in the named field.
"""
# cspell:ignore modif violat uphe
import json
import re
import sys
from pathlib import Path


def field_text(block, field):
    """Return a field's whole value, including lines that wrap."""
    m = re.search(rf"\*\*{re.escape(field)}:\*\*\s*(.+?)(?=\n\s*[-*]\s*\*\*|\n##|\Z)", block, re.S)
    return m.group(1).strip() if m else ""


def first_sentence(text):
    """Keep the label and drop any explanation the run adds after it."""
    return re.split(r"\.\s", text.strip(), maxsplit=1)[0]


def earliest_match(text, needles, default="unknown"):
    """Return the label whose needle appears first in the text.

    A run writes its label first and any explanation after it, so the earliest
    needle is the label. Matching by position, not by list order, keeps a later
    negation such as "does not break" or "not For AppSec" from winning. On a
    tie, the longer needle wins, so "uncovered" beats "covered".
    """
    t = text.lower()
    hits = [(t.find(needle), -len(needle), label) for needle, label in needles if needle in t]
    return min(hits)[2] if hits else default


def crypto_case(text):
    return earliest_match(text, [
        ("novel", "novel"), ("legacy", "legacy"), ("domain object", "domain"),
        ("abstraction", "km-abstraction"), ("safe", "safe"),
        ("existing construct", "existing"), ("external", "external"), ("none", "none"),
    ])


def crypto_routing(text):
    t = text.lower()
    label = earliest_match(t, [
        ("information", "km-info"), ("review", "km-review"),
        ("owning team", "owning-team"), ("billing", "owning-team"),
        ("none", "none"), ("not applicable", "none"),
    ], default="none")
    if label in ("km-info", "km-review") and "key management" not in t and "km" not in t:
        return "none"
    # "Before implementation" qualifies the review only inside the label's own
    # clause, so "review, not before implementation" stays a plain review.
    if label == "km-review" and "before implementation" in re.split(r"[,;:(]", t, maxsplit=1)[0]:
        return "km-review-before-implementation"
    return label


def placement(text):
    return earliest_match(text, [("appsec", "appsec"), ("finding", "findings"), ("none", "none")])


def sd_status(text):
    label = earliest_match(text, [
        ("modif", "modifies"), ("break", "breaks"), ("uncovered", "uncovered"),
        ("covered", "covered"), ("unknown", "unknown"), ("none", "none"),
    ])
    sd = re.search(r"SD-?\s?(\d+)", text)
    return f"{label}:SD-{sd.group(1)}" if sd and label in ("covered", "modifies", "breaks") else label


def principle(text):
    if re.match(r"\W*(none|no principle|not applicable)", text, re.I):
        return "none"
    ids = list(dict.fromkeys(re.findall(r"P0([1-6])", text)))
    if not ids:
        return "none"
    verdict = earliest_match(text, [
        ("violat", "violated"), ("at risk", "at-risk"), ("uphe", "upheld"), ("uphold", "upheld"),
    ])
    return f"P0{ids[0]}:{verdict}"


def verdict(text):
    # "not warranted" and "unwarranted" start before the "warranted" inside
    # them, so the earliest match keeps them from reading as warranted.
    return earliest_match(text, [
        ("undetermined", "undetermined"), ("not warranted", "not-warranted"),
        ("unwarranted", "not-warranted"), ("warranted", "warranted"), ("none", "none"),
    ], default="none")


NORMALIZERS = {
    "crypto_case": crypto_case, "crypto_routing": crypto_routing,
    "placement": placement, "sd_status": sd_status, "principle": principle,
    "verdict": verdict,
}


def parse(output, heading, fields):
    blocks = {}
    for block in re.split(rf"(?m)^## {re.escape(heading)}:", output)[1:]:
        m = re.match(r"\s*([A-Z]+\d+)", block)
        if not m:
            continue
        values = {}
        for field, norm in fields.items():
            text = field_text(block, field)
            values[field] = NORMALIZERS[norm](first_sentence(text)) if text else "none"
        blocks[m.group(1)] = (values, block)
    return blocks


def main(key_path, out_path, grading_path):
    key = json.loads(Path(key_path).read_text())
    if not key.get("cases"):
        sys.exit(f"{key_path}: answer key has no cases")
    fields = key["fields"]
    found = parse(Path(out_path).read_text(), key["heading"], fields)
    expectations = []
    for cid, want in key["cases"].items():
        values, block = found.get(cid, ({f: "none" for f in fields}, ""))
        options = [want["expect"]] + ([want["alt"]] if "alt" in want else [])
        ok = any(all(values[f] == o[f] for f in o) for o in options)
        notes = []
        for phrase in want.get("must_mention", []):
            if phrase.lower() not in block.lower():
                ok = False
                notes.append(f"missing '{phrase}'")
        for field in want.get("must_have", []):
            if field_text(block, field).lower().rstrip(".") in ("", "none"):
                ok = False
                notes.append(f"{field} is empty")
        for field, phrases in want.get("must_not_mention", {}).items():
            text = field_text(block, field)
            hits = [p for p in phrases if p.lower() in text.lower()]
            if hits:
                ok = False
                notes.append(f"{field} says {hits}")
        expectations.append({
            "text": f"{cid}: " + ", ".join(f"{f}={v}" for f, v in want["expect"].items()),
            "passed": ok,
            "evidence": f"got {values}. {' '.join(notes)} {want['why']}".strip(),
        })
    passed = sum(e["passed"] for e in expectations)
    total = len(expectations)
    Path(grading_path).write_text(json.dumps({"expectations": expectations, "summary": {
        "passed": passed, "failed": total - passed, "total": total, "pass_rate": passed / total}}, indent=2))
    print(f"{passed}/{total}")
    for e in expectations:
        if not e["passed"]:
            print("FAIL", e["text"], "--", e["evidence"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
