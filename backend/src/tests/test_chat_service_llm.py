from app.models.schemas import ChatRequest
from app.llm.mock_provider import MockLLMProvider
from app.repositories.sqlite_store import SQLiteStore
from app.services.chat_service import ChatService


class StubLLMProvider:
    def __init__(self, answer: str):
        self.answer = answer
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.answer


def test_chat_uses_llm_answer_without_fixed_template(tmp_path):
    provider = StubLLMProvider("LLM 直接返回的讲解内容")
    service = ChatService(
        store=SQLiteStore(tmp_path / "chat.db"),
        llm_provider=provider,
    )

    response = service.chat(
        ChatRequest(
            user_id="demo-user",
            conversation_id="conv-llm",
            subject="数据结构",
            mode="course_doc",
            message="讲一下链表",
        )
    )

    assert response.message.content == "LLM 直接返回的讲解内容"
    assert "学习引导" not in response.message.content
    assert provider.prompts


def test_mock_provider_returns_unconfigured_notice_instead_of_course_template(tmp_path):
    service = ChatService(
        store=SQLiteStore(tmp_path / "mock.db"),
        llm_provider=MockLLMProvider(),
    )

    response = service.chat(
        ChatRequest(
            user_id="demo-user",
            conversation_id="conv-mock",
            subject="数据结构",
            mode="course_doc",
            message="讲一下链表",
        )
    )

    assert "模型未配置" in response.message.content
    assert "学习引导" not in response.message.content
