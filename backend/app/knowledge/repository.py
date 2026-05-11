import json
from pathlib import Path

from app.models.schemas import CourseTopic


class CourseRepository:
    def __init__(self, topics: list[CourseTopic]):
        self.topics = topics

    @classmethod
    def from_default(cls) -> "CourseRepository":
        path = Path(__file__).with_name("ai_intro_course.json")
        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls([CourseTopic(**item) for item in payload["topics"]])

    def find_topics(self, keywords: list[str]) -> list[CourseTopic]:
        scored: list[tuple[int, CourseTopic]] = []
        for topic in self.topics:
            haystack = " ".join(
                [topic.name, topic.chapter, *topic.knowledge_points, *topic.resource_tags]
            )
            score = sum(1 for keyword in keywords if keyword and keyword in haystack)
            if score:
                scored.append((score, topic))
        return [topic for _, topic in sorted(scored, key=lambda item: item[0], reverse=True)]

