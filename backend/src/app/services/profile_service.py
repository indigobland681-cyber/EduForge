from app.models.domain import DATA_STRUCTURE_TOPICS
from app.models.schemas import LearningProfile
from app.repositories.sqlite_store import SQLiteStore


class ProfileService:
    def __init__(self, store: SQLiteStore):
        self.store = store

    def get(self, user_id: str) -> LearningProfile:
        return self.store.get_profile(user_id)

    def update_from_message(self, profile: LearningProfile, message: str, subject: str) -> LearningProfile:
        profile.current_subject = subject
        for topic in DATA_STRUCTURE_TOPICS:
            if topic in message:
                profile.current_knowledge_point = topic
                if topic not in profile.recent_records:
                    profile.recent_records.append(f"关注知识点：{topic}")
        if any(word in message for word in ["复习", "考试", "期末"]):
            profile.stage = "复习"
            self._append_unique(profile.learning_goals, "课程复习")
        if any(word in message for word in ["刷题", "题", "练习"]):
            profile.stage = "刷题"
            self._append_unique(profile.learning_goals, "专项训练")
        if any(word in message for word in ["项目", "实战", "案例"]):
            profile.stage = "项目实战"
            self._append_unique(profile.learning_goals, "项目实操")
        if any(word in message for word in ["不会", "不懂", "出错", "薄弱", "总是"]):
            self._append_unique(profile.weak_points, profile.current_knowledge_point)
        for mistake in ["边界条件", "指针", "复杂度", "递归", "下标"]:
            if mistake in message:
                self._append_unique(profile.common_mistakes, mistake)
                self._append_unique(profile.weak_points, mistake)
        if any(word in message for word in ["例子", "举例", "案例"]):
            profile.explanation_preference = "例子驱动"
        if any(word in message for word in ["代码", "Python", "C++"]):
            self._append_unique(profile.interests, "代码实现")
        profile.recent_records = profile.recent_records[-8:]
        self.store.save_profile(profile)
        return profile

    def apply_updates(self, user_id: str, updates: dict) -> LearningProfile:
        profile = self.get(user_id)
        data = profile.model_dump()
        data.update(updates)
        updated = LearningProfile(**data)
        self.store.save_profile(updated)
        return updated

    def mark_quiz_result(self, user_id: str, knowledge_point: str, is_correct: bool) -> LearningProfile:
        profile = self.get(user_id)
        if is_correct:
            self._append_unique(profile.mastered, knowledge_point)
        else:
            self._append_unique(profile.weak_points, knowledge_point)
            self._append_unique(profile.common_mistakes, "题目理解或边界条件判断")
        profile.recent_records.append(f"{knowledge_point} 答题{'正确' if is_correct else '错误'}")
        profile.recent_records = profile.recent_records[-8:]
        self.store.save_profile(profile)
        return profile

    def _append_unique(self, items: list[str], item: str) -> None:
        if item and item not in items:
            items.append(item)
