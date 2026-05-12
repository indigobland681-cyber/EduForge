from app.models.schemas import AssessmentAnswer, AssessmentReport, StudentProfile


class AssessmentAgent:
    def evaluate(self, answers: list[AssessmentAnswer], profile: StudentProfile) -> AssessmentReport:
        score = sum(1 for answer in answers if answer.answer in {"评估泛化能力", "过拟合"})
        weak_points = list(dict.fromkeys([*profile.weak_points, "模型评估"]))
        return AssessmentReport(
            score=score,
            total=len(answers),
            updated_weak_points=weak_points,
            feedback="系统会增加模型评估与过拟合的图示讲解和练习。",
        )

