from app.models.schemas import CourseContext, LearningPath, LearningPathNode, ResourceBundle, StudentProfile


class PathAgent:
    def plan(
        self, profile: StudentProfile, context: CourseContext, resources: ResourceBundle
    ) -> LearningPath:
        hours = profile.time_budget.hours_per_week or 4
        unit = max(45, min(120, hours * 20))
        return LearningPath(
            nodes=[
                LearningPathNode(
                    topic="概率基础快速补齐",
                    duration_minutes=unit,
                    prerequisites=[],
                    resources=["讲解文档"],
                    practice="完成 2 道概念题",
                    mastery_standard="能解释概率在模型评估中的作用",
                ),
                LearningPathNode(
                    topic=context.topic.name,
                    duration_minutes=unit,
                    prerequisites=context.topic.prerequisites,
                    resources=["讲解文档", "思维导图"],
                    practice="完成资源包中的选择题",
                    mastery_standard="能区分训练集、测试集和过拟合",
                ),
                LearningPathNode(
                    topic="代码实验复盘",
                    duration_minutes=unit,
                    prerequisites=[context.topic.name],
                    resources=[resources.code_lab.title],
                    practice="运行 Python 代码并记录观察",
                    mastery_standard="能根据实验结果解释泛化能力",
                ),
            ]
        )

