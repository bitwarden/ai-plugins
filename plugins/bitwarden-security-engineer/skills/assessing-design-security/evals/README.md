# Evals: assessing-design-security

Eval set for the `assessing-design-security` skill. Each case isolates one of the skill's required findings so a run can be graded deterministically.

These evals moved from `bitwarden/tech-breakdowns`, where this logic lived as the drafting-breakdown Security scan reference. The fixtures are synthetic plans. They are not real Bitwarden code or decisions.

## Files

- `evals.json`: the five cases (crypto classification, AppSec split, Security Definition coverage, principles, threat modeling verdict).
- `fixtures/*-cases.md`: the case inputs a run sees.
- `*-answer-key.json`: the expected answers. A run must not see these.
- `grade_cases.py`: grades a run's markdown output against an answer key. Each field is graded by the label the run wrote first, so a later negation such as "does not break" does not change the grade.
- `test_grade_cases.py`: regression tests for the grader. Run with `python3 -I test_grade_cases.py`.

## How to run

Run each case with the skill and with its `control` prompt, save the run's markdown output, then grade it:

```bash
python3 grade_cases.py <answer-key.json> <findings.md> <grading.json>
```

The grader reads the block heading and fields named in the answer key, so the run must use the skill's finding shape.
