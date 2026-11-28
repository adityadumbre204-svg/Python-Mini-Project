# Placement Eligibility and Skill-Gap Analyzer

A Python command-line project that compares student profiles with placement
roles. It validates CSV and JSON input, calculates skill-match scores,
checks academic thresholds, and writes a detailed placement report.

## Requirements

- Python 3.10 or later
- Python standard library only
- No `pandas`, third-party packages, or external services

## Project files

| File | Purpose |
|---|---|
| `analyzer.py` | Main program |
| `students.csv` | Student records |
| `jobs.csv` | Placement role requirements |
| `skill_categories.json` | Nested skill categories |
| `placement_report.csv` | Generated comparison report |
| `tests/test_analyzer.py` | Unit tests |

## Input format

### `students.csv`

Required columns:

```text
ID, name, programme, percentage, cgpa, skills
```

- Enter a percentage or CGPA, or enter both.
- Percentage must be from `0` to `100`.
- CGPA must be from `0` to `10`.
- Separate multiple skills with semicolons.

Example:

```csv
ID,name,programme,percentage,cgpa,skills
S001,Aarav Shah,BCA,82,,Python; SQL; Git
S002,Meera Rao,MCA,,8.4,Python; SQL; Docker
```

### `jobs.csv`

Required columns:

```text
role_id, role_title, min_percentage, min_cgpa, required_skills
```

- At least one academic threshold is required.
- Minimum percentage must be from `0` to `100`.
- Minimum CGPA must be from `0` to `10`.
- Separate multiple required skills with semicolons.

Example:

```csv
role_id,role_title,min_percentage,min_cgpa,required_skills
R001,Python API Intern,70,,Python; SQL; Git
R002,Backend Developer,,8.0,Python; SQL; Docker
```

### `skill_categories.json`

The category file may contain nested dictionaries and lists. Empty containers
and scalar values are valid recursive base cases.

```json
{
  "Programming": {
    "Python": ["FastAPI", "Django"]
  },
  "Tools": ["Git", "Docker"]
}
```

## Running the project

Place `students.csv`, `jobs.csv`, and `skill_categories.json` beside
`analyzer.py`, then run:

```bash
python3 analyzer.py
```

Use custom file paths with optional arguments:

```bash
python3 analyzer.py \
  --students students.csv \
  --jobs jobs.csv \
  --report placement_report.csv \
  --categories skill_categories.json
```

Command-line arguments:

| Argument | Default |
|---|---|
| `--students` | `students.csv` |
| `--jobs` | `jobs.csv` |
| `--report` | `placement_report.csv` |
| `--categories` | `skill_categories.json` |

## How matching works

### Skill match formula

```text
Skill Match Score =
    Matched Required Skills
    / Total Required Skills
    × 100
```

Each required skill has equal weight. Skills are compared as normalized,
case-insensitive keywords. Semicolons separate skills in the CSV files.

A role with no required skills receives a `100%` skill match, but it may still
fail the academic criteria.

### Eligibility classification

The classification is `MEETS STATED CRITERIA` only when:

- All supplied academic thresholds are met.
- The student has the required academic value for every supplied threshold.
- Every required skill is present.

Otherwise, the classification is `DOES NOT MEET STATED CRITERIA`.

The generated report includes the match score, matched skills, missing skills,
unmet criteria, and final classification.

## Output

The program:

- Writes one row for every student-role combination to `placement_report.csv`.
- Prints a compact results table in the terminal.
- Counts and lists leaf labels in `skill_categories.json`.

Example output field:

```text
MEETS STATED CRITERIA
```

## Recursive category functions

`count_nested()` recursively counts scalar leaf values in dictionaries and
lists. `walk_category()` recursively collects their labels.

Empty containers and scalar values act as base cases. This stops recursion
from continuing through a branch. Deep structures that exceed Python's
recursion limit can still raise `RecursionError`.

## Validation

The program reports:

- Missing input or category files
- Missing CSV header columns
- Malformed CSV rows
- Required blank fields
- Invalid or non-finite numbers
- Negative academic values
- Percentage values above `100`
- CGPA values above `10`
- Jobs without academic thresholds
- Malformed category JSON
- No student-role combinations

## Testing

Run the unit test suite with:

```bash
python3 -m unittest discover -s tests -v
```

The tests cover skill normalization, numeric validation, recursive category
functions, matching, missing skills, and eligibility classification.

## Interpretation

This analyzer performs deterministic keyword matching. It is not a competence
assessment and does not infer skills from names, programmes, colleges, or
other proxies.

The comparison can miss:

- Synonyms
- Context
- Skill proficiency
- Work experience
- Supporting evidence

Students should review decisions, and placement teams can verify eligibility
through interviews, work samples, or skills assessments.














<img width="1470" height="956" alt="Screenshot 2026-11-28 at 15 19 52" src="https://github.com/user-attachments/assets/1853ca4b-89e5-4bb4-a114-832e6327fd09" />
