from services.validation import validate_scores

class GradeService:
    """Sample grading policy; institutions should approve their own grading scale."""
    @staticmethod
    def calculate(ca, exam):
        validate_scores(ca, exam)
        total = round(float(ca) + float(exam), 2)
        if total >= 80: letter, point, remark = "A", 4.0, "Excellent"
        elif total >= 70: letter, point, remark = "B", 3.0, "Very Good"
        elif total >= 60: letter, point, remark = "C", 2.0, "Good"
        elif total >= 50: letter, point, remark = "D", 1.0, "Pass"
        elif total >= 40: letter, point, remark = "E", 0.5, "Marginal Pass"
        else: letter, point, remark = "F", 0.0, "Fail"
        return {"total_score": total, "grade_letter": letter,
                "grade_point": point, "remark": remark}

    @staticmethod
    def gpa(grade_points):
        return round(sum(grade_points) / len(grade_points), 2) if grade_points else 0.0

    @staticmethod
    def is_at_risk(gpa):
        return float(gpa) < 2.0
