"""Transparent, input-only placement eligibility and skill-gap analyzer."""
import argparse, csv, json, math, re
from pathlib import Path

STUDENT_COLUMNS = {"ID", "name", "programme", "percentage", "cgpa", "skills"}
JOB_COLUMNS = {"role_id", "role_title", "min_percentage", "min_cgpa", "required_skills"}

class InputDataError(ValueError):
    """Raised when input records are malformed or invalid."""

def normalize_skill(skill):
    """Normalize case and surrounding/repeated whitespace; do not infer synonyms."""
    return " ".join(skill.strip().casefold().split())

def split_skills(value):
    if not value or not value.strip():
        return set()
    return {normalize_skill(s) for s in value.split(";") if s.strip()}

def parse_optional_number(value, field, row_label):
    if value is None or not value.strip():
        return None
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise InputDataError(f"{row_label}: invalid number in {field}: {value!r}") from exc
    if not math.isfinite(number):
        raise InputDataError(f"{row_label}: invalid number in {field}: {value!r}")
    if number < 0:
        raise InputDataError(f"{row_label}: {field} cannot be negative")
    return number

def read_csv(path, required_columns):
    path = Path(path)
    try:
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise InputDataError(f"{path}: missing header")
            missing = required_columns - set(reader.fieldnames)
            if missing:
                raise InputDataError(f"{path}: missing columns: {', '.join(sorted(missing))}")
            rows=[]
            for line, row in enumerate(reader, start=2):
                if None in row or any(v is None for v in row.values()):
                    raise InputDataError(f"{path}: malformed row at line {line}")
                if not any((v or "").strip() for v in row.values()):
                    continue
                rows.append(row)
            return rows
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Input file not found: {path}") from exc
    except csv.Error as exc:
        raise InputDataError(f"{path}: malformed CSV: {exc}") from exc

def validate_student(row, index):
    label=f"student row {index}"
    if not row["ID"].strip() or not row["name"].strip() or not row["programme"].strip():
        raise InputDataError(f"{label}: ID, name and programme are required")
    percentage=parse_optional_number(row["percentage"], "percentage", label)
    cgpa=parse_optional_number(row["cgpa"], "cgpa", label)
    if percentage is None and cgpa is None:
        raise InputDataError(f"{label}: provide percentage or CGPA")
    if percentage is not None and percentage > 100:
        raise InputDataError(f"{label}: percentage must be between 0 and 100")
    if cgpa is not None and cgpa > 10:
        raise InputDataError(f"{label}: CGPA must be between 0 and 10")
    return {**row, "_percentage": percentage, "_cgpa": cgpa,
            "_skills": split_skills(row["skills"])}

def validate_job(row, index):
    label=f"job row {index}"
    if not row["role_id"].strip() or not row["role_title"].strip():
        raise InputDataError(f"{label}: role_id and role_title are required")
    p=parse_optional_number(row["min_percentage"], "min_percentage", label)
    c=parse_optional_number(row["min_cgpa"], "min_cgpa", label)
    if p is None and c is None:
        raise InputDataError(f"{label}: provide min_percentage or min_cgpa")
    if p is not None and p > 100:
        raise InputDataError(f"{label}: min_percentage cannot exceed 100")
    if c is not None and c > 10:
        raise InputDataError(f"{label}: min_cgpa cannot exceed 10")
    return {**row, "_min_percentage":p, "_min_cgpa":c,
            "_required":split_skills(row["required_skills"])}

def score_and_explain(student, job):
    matched=student["_skills"] & job["_required"]
    missing=job["_required"] - student["_skills"]
    score=100.0 if not job["_required"] else 100*len(matched)/len(job["_required"])
    unmet=[]
    if job["_min_percentage"] is not None:
        if student["_percentage"] is None:
            unmet.append("percentage not provided")
        elif student["_percentage"] < job["_min_percentage"]:
            unmet.append(f"percentage {student['_percentage']:g} below minimum {job['_min_percentage']:g}")
    if job["_min_cgpa"] is not None:
        if student["_cgpa"] is None:
            unmet.append("CGPA not provided")
        elif student["_cgpa"] < job["_min_cgpa"]:
            unmet.append(f"CGPA {student['_cgpa']:g} below minimum {job['_min_cgpa']:g}")
    if missing:
        unmet.append("missing required skills: " + "; ".join(sorted(missing)))
    return {
        "student_id":student["ID"], "student_name":student["name"],
        "programme":student["programme"], "role_id":job["role_id"],
        "role_title":job["role_title"], "skill_match_score":round(score,2),
        "matched_skills":"; ".join(sorted(matched)),
        "missing_skills":"; ".join(sorted(missing)),
        "unmet_criteria":"; ".join(unmet),
        "classification":"MEETS STATED CRITERIA" if not unmet else "DOES NOT MEET STATED CRITERIA"
    }

def walk_category(tree):
    """Recursively return leaf skill labels in a nested dict/list structure.
    Base case: a non-container value (or empty container) contributes no children
    and ends that branch, preventing unbounded recursive calls.
    """
    if not isinstance(tree, (dict, list)) or not tree:
        return []
    found=[]
    items=tree.items() if isinstance(tree,dict) else enumerate(tree)
    for key, child in items:
        if isinstance(child, (dict,list)):
            found.extend(walk_category(child))
        else:
            found.append(str(child))
    return found

def count_nested(tree):
    """Count leaves; empty container and scalar are base cases."""
    if not isinstance(tree,(dict,list)) or not tree:
        return 0
    values=tree.values() if isinstance(tree,dict) else tree
    return sum(count_nested(v) if isinstance(v,(dict,list)) else 1 for v in values)

def load_categories(path):
    try:
        with Path(path).open(encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Category file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise InputDataError(f"Malformed category JSON: {exc}") from exc

def run(students_path, jobs_path, report_path):
    students=[validate_student(r,i) for i,r in enumerate(read_csv(students_path,STUDENT_COLUMNS),2)]
    jobs=[validate_job(r,i) for i,r in enumerate(read_csv(jobs_path,JOB_COLUMNS),2)]
    output=[score_and_explain(s,j) for s in students for j in jobs]
    if not output:
        raise InputDataError("No student/job combinations to report")
    output.sort(key=lambda row: (row["student_id"].casefold(), row["role_title"].casefold()))
    with Path(report_path).open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(output[0]))
        writer.writeheader(); writer.writerows(output)
    return output

def print_table(rows):
    """Print a compact text table for the generated student-role results."""
    columns = [
        ("student_id", "Student ID"),
        ("student_name", "Name"),
        ("role_title", "Role"),
        ("skill_match_score", "Skill Match"),
        ("missing_skills", "Missing Skills"),
        ("classification", "Classification"),
    ]

    rendered = [
        [str(row[column_key]).replace("\n", " ") for column_key, _ in columns]
        for row in rows
    ]
    widths = [
        max(len(label), *(len(rendered_row[index]) for rendered_row in rendered))
        for index, (_, label) in enumerate(columns)
    ]

    def format_row(values):
        return "| " + " | ".join(
            value.ljust(widths[index])
            for index, value in enumerate(values)
        ) + " |"

    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    print(separator)
    print(format_row([label for _, label in columns]))
    print(separator)
    for rendered_row in rendered:
        print(format_row(rendered_row))
    print(separator)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--students",default="students.csv")
    parser.add_argument("--jobs",default="jobs.csv")
    parser.add_argument("--report",default="placement_report.csv")
    parser.add_argument("--categories",default="skill_categories.json")
    args=parser.parse_args()
    try:
        results=run(args.students,args.jobs,args.report)
        tree=load_categories(args.categories)
        print(f"Report written: {args.report} ({len(results)} student-role comparisons)")
        print_table(results)
        print(f"Nested skill category leaves: {count_nested(tree)}")
        print(f"Leaf labels: {', '.join(walk_category(tree))}")
    except (InputDataError, FileNotFoundError, PermissionError) as exc:
        parser.error(str(exc))

if __name__=="__main__":
    main()
