from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_chat_updates_profile_and_returns_guided_recommendations():
    response = client.post(
        "/api/chat",
        json={
            "user_id": "demo-user",
            "conversation_id": "conv-test",
            "subject": "数据结构",
            "mode": "course_doc",
            "message": "我想复习链表，指针和边界条件总是出错，最好用例子讲。",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["profile"]["current_subject"] == "数据结构"
    assert payload["profile"]["current_knowledge_point"] == "链表"
    assert "边界条件" in payload["profile"]["weak_points"]
    assert len(payload["recommendations"]) >= 3
    assert payload["mode_result"]["mode"] == "course_doc"


def test_profile_endpoint_returns_structured_learning_profile():
    response = client.get("/api/profile/demo-user")

    assert response.status_code == 200
    payload = response.json()
    assert payload["user_id"] == "demo-user"
    assert "recent_records" in payload


def test_quiz_generate_and_submit_records_weakness():
    generated = client.post(
        "/api/quiz/generate",
        json={"user_id": "demo-user", "knowledge_point": "栈", "difficulty": "入门", "count": 3},
    )

    assert generated.status_code == 200
    questions = generated.json()["questions"]
    assert questions[0]["knowledge_point"] == "栈"
    assert questions[0]["type"] in {"single_choice", "true_false", "fill_blank", "short_answer", "code"}

    submitted = client.post(
        "/api/quiz/submit",
        json={"user_id": "demo-user", "question_id": questions[0]["id"], "answer": "错误答案"},
    )
    assert submitted.status_code == 200
    assert submitted.json()["is_correct"] is False


def test_mindmap_code_and_project_endpoints_return_mode_specific_outputs():
    mindmap = client.post(
        "/api/mindmap/generate",
        json={"user_id": "demo-user", "knowledge_point": "树", "scope": "knowledge_point"},
    )
    code = client.post(
        "/api/code/explain",
        json={"user_id": "demo-user", "knowledge_point": "二叉树遍历", "language": "Python"},
    )
    project = client.post(
        "/api/project/generate",
        json={"user_id": "demo-user", "case_name": "表达式求值器", "difficulty": "中等"},
    )

    assert mindmap.status_code == 200
    assert mindmap.json()["mindmap"]["title"] == "树"
    assert code.status_code == 200
    assert "复杂度" in code.json()["analysis"]
    assert project.status_code == 200
    assert "modules" in project.json()["project"]


def test_chat_stream_uses_server_sent_events():
    with client.stream(
        "POST",
        "/api/chat/stream",
        json={"user_id": "demo-user", "mode": "course_doc", "message": "讲讲排序"},
    ) as response:
        body = "".join(response.iter_text())

    assert response.status_code == 200
    assert "data:" in body
    assert "[DONE]" in body
