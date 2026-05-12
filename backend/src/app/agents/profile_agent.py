import re

from app.models.schemas import StudentProfile, TimeBudget


class ProfileAgent:
    def extract(self, message: str) -> StudentProfile:
        return StudentProfile(
            knowledge_level=self._knowledge_level(message),
            goals=self._goals(message),
            weak_points=self._weak_points(message),
            cognitive_style=self._cognitive_style(message),
            practice_preference=self._practice_preference(message),
            time_budget=TimeBudget(hours_per_week=self._hours_per_week(message)),
        )

    def _knowledge_level(self, message: str) -> str:
        if "零基础" in message or "没学过" in message:
            return "零基础"
        if "学过一点" in message or "一点" in message or "入门" in message:
            return "入门"
        if "熟悉" in message:
            return "熟悉"
        return "入门"

    def _goals(self, message: str) -> list[str]:
        goals: list[str] = []
        if "复习" in message or "考试" in message:
            goals.append("考试复习")
        if "项目" in message or "实践" in message:
            goals.append("项目实践")
        if "竞赛" in message:
            goals.append("竞赛准备")
        if not goals:
            goals.append("理解课程核心概念")
        return goals

    def _weak_points(self, message: str) -> list[str]:
        weak_points: list[str] = []
        if "概率" in message:
            weak_points.append("概率基础")
        if "数学" in message or "线性代数" in message:
            weak_points.append("数学基础")
        if "搜索" in message:
            weak_points.append("状态空间搜索")
        if "模型评估" in message:
            weak_points.append("模型评估")
        return weak_points

    def _cognitive_style(self, message: str) -> str:
        if "图" in message or "思维导图" in message:
            return "图示型"
        if "代码" in message or "Python" in message:
            return "实践型"
        if "案例" in message:
            return "案例型"
        return "案例型"

    def _practice_preference(self, message: str) -> str:
        if "编程" in message or "代码" in message or "Python" in message:
            return "混合练习"
        if "选择题" in message:
            return "选择题"
        return "混合练习"

    def _hours_per_week(self, message: str) -> int | None:
        match = re.search(r"每周\s*(\d+)\s*小时", message)
        if match:
            return int(match.group(1))
        return None

