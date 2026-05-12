from app.services.orchestrator import LearningOrchestrator


def test_orchestrator_generates_complete_demo_bundle():
    orchestrator = LearningOrchestrator.create_demo()

    result = orchestrator.generate("我想两周内复习机器学习，概率基础比较弱。")

    assert len(result.run.steps) == 6
    assert result.resources.topic == "机器学习基础"
    assert len(result.resources.exercises) >= 2
    assert len(result.learning_path.nodes) >= 3
    assert result.safety.status in {"passed", "needs_review"}
