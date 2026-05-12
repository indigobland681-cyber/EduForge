from app.knowledge.repository import CourseRepository
from app.models.schemas import CourseContext, StudentProfile


class CourseAgent:
    def __init__(self, repository: CourseRepository):
        self.repository = repository

    def match(self, profile: StudentProfile, message: str) -> CourseContext:
        keywords = [*profile.weak_points, *profile.goals]
        if "机器学习" in message:
            keywords.append("机器学习")
        if "模型评估" in message:
            keywords.append("模型评估")
        topics = self.repository.find_topics(keywords)
        topic = topics[0] if topics else self.repository.topics[0]
        return CourseContext(topic=topic, matched_keywords=keywords)

