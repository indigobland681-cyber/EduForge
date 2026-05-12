import uuid
from dataclasses import dataclass

from app.llm.base import LLMProvider
from app.llm.factory import create_llm_provider
from app.llm.mock_provider import MockLLMProvider
from app.llm.prompts.chat_answer import build_chat_prompt
from app.models.schemas import ChatMessage, ChatRequest, ChatResponse, LearningProfile, SafetyCheckResult
from app.repositories.sqlite_store import SQLiteStore
from app.services.mode_router import ModeRouter
from app.services.profile_service import ProfileService
from app.services.quiz_service import QuizService
from app.services.recommendation_service import RecommendationService
from app.services.safety_service import SafetyService


@dataclass
class ChatContext:
    conversation_id: str
    profile: LearningProfile
    safety: SafetyCheckResult
    prompt: str | None = None


class ChatService:
    def __init__(self, store: SQLiteStore | None = None, llm_provider: LLMProvider | None = None):
        self.store = store or SQLiteStore()
        self.profile_service = ProfileService(self.store)
        self.safety_service = SafetyService()
        self.recommendation_service = RecommendationService()
        self.quiz_service = QuizService(self.store)
        self.mode_router = ModeRouter(self.quiz_service)
        self.llm_provider = llm_provider or create_llm_provider()

    def chat(self, request: ChatRequest) -> ChatResponse:
        context = self.prepare_chat(request)
        if not context.safety.passed:
            answer = "这个请求包含不适合学习场景的内容，我不能继续生成。可以换成课程概念、代码解释或练习题请求。"
        else:
            answer = self.answer_from_prompt(context.prompt or "")
        return self.finalize_chat(request, context, answer)

    def prepare_chat(self, request: ChatRequest) -> ChatContext:
        safety = self.safety_service.check(request.message)
        conversation_id = request.conversation_id or f"conv-{uuid.uuid4().hex[:8]}"
        profile = self.profile_service.get(request.user_id)
        profile = self.profile_service.update_from_message(profile, request.message, request.subject)
        title = request.message[:24] or "数据结构学习"
        self.store.upsert_conversation(conversation_id, request.user_id, title, request.subject, request.mode)
        self.store.add_message(conversation_id, ChatMessage(role="user", content=request.message))
        prompt = self.build_prompt(request, profile) if safety.passed else None
        return ChatContext(conversation_id=conversation_id, profile=profile, safety=safety, prompt=prompt)

    def finalize_chat(self, request: ChatRequest, context: ChatContext, answer: str) -> ChatResponse:
        assistant = ChatMessage(role="assistant", content=answer)
        self.store.add_message(context.conversation_id, assistant)
        mode_result = self.mode_router.generate(request.user_id, request.mode, context.profile, request.message, answer)
        recommendations = self.recommendation_service.generate(context.profile, request.mode)
        return ChatResponse(
            conversation_id=context.conversation_id,
            message=assistant,
            profile=context.profile,
            mode_result=mode_result,
            recommendations=recommendations,
            safety=context.safety,
        )

    def build_prompt(self, request: ChatRequest, profile: LearningProfile) -> str:
        profile_summary = (
            f"阶段={profile.stage}; 基础={profile.level}; "
            f"薄弱点={profile.weak_points}; 偏好={profile.explanation_preference}"
        )
        return build_chat_prompt(
            request.subject,
            request.mode,
            profile.current_knowledge_point,
            request.message,
            profile_summary,
        )

    def answer_from_prompt(self, prompt: str) -> str:
        if isinstance(self.llm_provider, MockLLMProvider):
            return "模型未配置：请在后端环境变量中配置星火 X2 凭证后再生成回答。"
        try:
            generated = self.llm_provider.complete(prompt).strip()
            if generated:
                return generated
            return "模型返回了空内容，请稍后重试或换一个更具体的问题。"
        except Exception:
            return "模型调用失败：请检查星火 X2 凭证、网络连接或服务状态后重试。"
