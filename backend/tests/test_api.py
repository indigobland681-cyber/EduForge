from fastapi.testclient import TestClient

from app.main import app


def test_generate_api_returns_agent_run_and_resources():
    client = TestClient(app)

    response = client.post("/api/generate", json={"message": "我想复习机器学习，概率基础比较弱。"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["run"]["steps"]
    assert payload["resources"]["topic"] == "机器学习基础"


def test_assessment_submit_returns_feedback_report():
    client = TestClient(app)

    response = client.post(
        "/api/assessment/submit",
        json={"answers": [{"question_id": "q1", "answer": "评估泛化能力"}]},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["score"] == 1
    assert payload["total"] == 1
    assert "模型评估" in payload["updated_weak_points"]
