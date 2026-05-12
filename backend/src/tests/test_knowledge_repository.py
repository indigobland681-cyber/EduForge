from app.knowledge.repository import CourseRepository


def test_find_topic_by_keyword_returns_machine_learning():
    repo = CourseRepository.from_default()

    result = repo.find_topics(["机器学习", "模型评估"])

    assert result[0].name == "机器学习基础"
    assert "模型评估" in result[0].knowledge_points
