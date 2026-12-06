import unittest
from services.grade_service import GradeService
from services.validation import validate_age, validate_person, validate_scores


class GradeServiceTests(unittest.TestCase):
    def test_grade_boundaries(self):
        cases = [
            (80, "A", 4.0),
            (70, "B", 3.0),
            (60, "C", 2.0),
            (50, "D", 1.0),
            (40, "E", 0.5),
            (39.99, "F", 0.0),
        ]
        for total, letter, point in cases:
            with self.subTest(total=total):
                result = GradeService.calculate(min(total, 40), max(0, total - 40)) if total > 40 else GradeService.calculate(total, 0)
                self.assertEqual(result["grade_letter"], letter)
                self.assertEqual(result["grade_point"], point)

    def test_maximum_score(self):
        result = GradeService.calculate(40, 60)
        self.assertEqual(result["total_score"], 100.0)
        self.assertEqual(result["grade_letter"], "A")

    def test_score_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_scores(41, 50)
        with self.assertRaises(ValueError):
            validate_scores(20, 61)

    def test_gpa(self):
        self.assertEqual(GradeService.gpa([4.0, 3.0, 2.0]), 3.0)
        self.assertEqual(GradeService.gpa([]), 0.0)

    def test_risk_threshold(self):
        self.assertTrue(GradeService.is_at_risk(1.99))
        self.assertFalse(GradeService.is_at_risk(2.0))


class ValidationTests(unittest.TestCase):
    def test_age_range(self):
        validate_age(18)
        with self.assertRaises(ValueError):
            validate_age(15)
        with self.assertRaises(ValueError):
            validate_age(61)

    def test_person_name_and_password(self):
        validate_person("A Student", "23276123456", "long-password")
        with self.assertRaises(ValueError):
            validate_person("   ")
        with self.assertRaises(ValueError):
            validate_person("A Student", password="short")


if __name__ == "__main__":
    unittest.main()
