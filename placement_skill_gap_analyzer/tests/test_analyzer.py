import unittest, tempfile, csv
from pathlib import Path
from analyzer import (walk_category, count_nested, normalize_skill, split_skills,
                      validate_student, validate_job, score_and_explain, InputDataError)

class AnalyzerTests(unittest.TestCase):
    def test_recursive_empty_category(self):
        self.assertEqual(walk_category({}), [])
        self.assertEqual(count_nested({}), 0)
    def test_recursive_single_child(self):
        tree={"Programming":["Python"]}
        self.assertEqual(count_nested(tree), 1)
        self.assertEqual(walk_category(tree), ["Python"])
    def test_recursive_several_levels_and_leaves(self):
        tree={"Programming":{"Python":{"Web":["FastAPI"]}},"Data":["SQL"]}
        self.assertEqual(count_nested(tree), 2)
        self.assertEqual(set(walk_category(tree)), {"FastAPI","SQL"})
    def test_recursive_scalar_dictionary_leaf(self):
        tree={"Programming":"Python","Data":{"SQL":"PostgreSQL"}}
        self.assertEqual(count_nested(tree), 2)
        self.assertEqual(set(walk_category(tree)), {"Python","PostgreSQL"})
    def test_normalization(self):
        self.assertEqual(normalize_skill("  FASTapi  "), "fastapi")
        self.assertEqual(split_skills("Python; python ; SQL"), {"python","sql"})
    def test_eligibility_and_explanation(self):
        s=validate_student({"ID":"1","name":"A","programme":"BCA","percentage":"80",
                            "cgpa":"","skills":"Python;SQL"},2)
        j=validate_job({"role_id":"R","role_title":"Role","min_percentage":"70",
                        "min_cgpa":"","required_skills":"Python;Git"},2)
        result=score_and_explain(s,j)
        self.assertEqual(result["skill_match_score"],50.0)
        self.assertEqual(result["missing_skills"],"git")
        self.assertEqual(result["classification"],"DOES NOT MEET STATED CRITERIA")
    def test_invalid_numeric_input(self):
        with self.assertRaises(InputDataError):
            validate_student({"ID":"1","name":"A","programme":"BCA","percentage":"abc",
                              "cgpa":"","skills":"Python"},2)
        with self.assertRaises(InputDataError):
            validate_student({"ID":"1","name":"A","programme":"BCA","percentage":"nan",
                              "cgpa":"","skills":"Python"},2)

if __name__=="__main__": unittest.main()
