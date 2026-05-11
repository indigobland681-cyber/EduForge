from app.agents.profile_agent import ProfileAgent


def test_extract_profile_from_student_message():
    agent = ProfileAgent()

    profile = agent.extract("我学过一点 Python，但概率论不好，想两周内复习机器学习，每周 6 小时。")

    assert profile.knowledge_level == "入门"
    assert "概率基础" in profile.weak_points
    assert "考试复习" in profile.goals
    assert profile.time_budget.hours_per_week == 6
