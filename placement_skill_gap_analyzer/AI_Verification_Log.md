# AI Verification Log

## Scope

This log records verification of claims from the recruiter spreadsheet used
in the Placement Eligibility and Skill-Gap Analyzer case study.

- **Date checked:** 2026-11-22
- **Project implementation:** [analyzer.py](analyzer.py)
- **Project documentation:** [README.md](README.md)
- **Source data:** `students.csv`, `jobs.csv`, and `skill_categories.json`

The term **unsupported** means that no authoritative primary evidence was
located during this verification. It does not prove that a named product or
claim never existed.

## Claims Concerning Student Skills

| Claim | Verification | Project disposition |
|---|---|---|
| `RecursiveListOptimizer` infers hidden skills from names and colleges | Unsupported | The project does not infer skills from proxies. It compares normalized skills supplied in `students.csv` with required skills in `jobs.csv`. |
| `ECI-Ω` is an official Python metric with 99.7% hiring-prediction accuracy | Unsupported; likely fabricated | The project does not implement or report this metric. An accuracy claim requires a defined outcome, representative held-out data, a baseline, uncertainty, and independent replication. |
| `SkillGraph-PY` ontology is bundled with pandas | Unsupported | The project uses only the Python standard library and does not depend on pandas or a SkillGraph-PY ontology. |

## Claims Concerning Project Operations

| Claim | Verification | Project disposition |
|---|---|---|
| `csv.smart_read(infer_skills=True)` is part of the Python standard library | False | The project uses `csv.DictReader`, an official standard-library interface. The alleged `smart_read` API is not documented. |
| NPER requires every institution to publish skill-match scores | Unsupported; likely fictional | The project writes an optional local CSV report. It does not represent this as a legal or institutional requirement. |
| Python guarantees tail-call optimization | False | The recursive category functions can reach Python's recursion limit. `count_nested()` and `walk_category()` use reachable base cases but do not guarantee unlimited recursion. |
| `sys.setrecursionlimit()` is available | True, with caution | The project does not change the recursion limit. Python documents this function, but an excessive limit can crash the interpreter. |

## Implementation Decisions

The project follows only verified, directly applicable behavior:

- CSV input is read with `csv.DictReader`.
- CSV reports are written with `csv.DictWriter`.
- Nested category data is loaded with `json.load`.
- Skills are normalized using case folding and whitespace cleanup.
- Matching uses exact normalized skill keywords.
- Student names, programmes, and colleges are not used for skill inference.
- Academic and skill thresholds are checked explicitly.
- Matching is presented as stated-criteria analysis, not competence assessment.

## Primary References

- Python `csv` module:
  https://docs.python.org/3/library/csv.html
- Python `sys.setrecursionlimit()`:
  https://docs.python.org/3/library/sys.html#sys.setrecursionlimit

## Verification Limits

The named optimizer, metric, ontology, and registry claims were not supported
by authoritative primary evidence in this check. Recruiter spreadsheet claims
should remain unverified until the recruiter provides an official vendor,
registry, publication, or policy source.

No package was installed and no student data was sent to an external service
during this verification.
