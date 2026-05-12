from typing import Any, Literal

from pydantic import BaseModel, Field


class CourseTopic(BaseModel):
    id: str
    name: str
    chapter: str
    difficulty: str
    prerequisites: list[str] = Field(default_factory=list)
    knowledge_points: list[str] = Field(default_factory=list)
    resource_tags: list[str] = Field(default_factory=list)


class TimeBudget(BaseModel):
    hours_per_week: int | None = None
    deadline: str | None = None


class StudentProfile(BaseModel):
    id: str = "profile_demo_001"
    knowledge_level: str = "入门"
    goals: list[str] = Field(default_factory=list)
    weak_points: list[str] = Field(default_factory=list)
    cognitive_style: str = "案例型"
    practice_preference: str = "混合练习"
    time_budget: TimeBudget = Field(default_factory=TimeBudget)
    feedback_history: list[str] = Field(default_factory=list)


class AgentStep(BaseModel):
    agent: str
    status: Literal["pending", "running", "completed", "needs_review", "failed"]
    summary: str
    input_summary: str | None = None
    output_summary: str | None = None


class AgentRun(BaseModel):
    run_id: str
    status: Literal["pending", "running", "completed", "failed"]
    steps: list[AgentStep]


class Exercise(BaseModel):
    question: str
    options: list[str] = Field(default_factory=list)
    answer: str
    explanation: str
    difficulty: str
    knowledge_point: str


class ReadingItem(BaseModel):
    title: str
    source_type: str
    keywords: list[str]
    note: str


class CodeLab(BaseModel):
    title: str
    task: str
    starter_code: str
    expected_observation: str


class ResourceBundle(BaseModel):
    topic: str
    explanation_markdown: str
    mindmap_mermaid: str
    exercises: list[Exercise]
    readings: list[ReadingItem]
    code_lab: CodeLab


class LearningPathNode(BaseModel):
    topic: str
    duration_minutes: int
    prerequisites: list[str]
    resources: list[str]
    practice: str
    mastery_standard: str


class LearningPath(BaseModel):
    nodes: list[LearningPathNode]


class SafetyReview(BaseModel):
    status: Literal["passed", "needs_review"]
    notes: list[str]


class AssessmentAnswer(BaseModel):
    question_id: str
    answer: str


class AssessmentReport(BaseModel):
    score: int
    total: int
    updated_weak_points: list[str]
    feedback: str


class GenerateRequest(BaseModel):
    message: str


class GenerateResponse(BaseModel):
    profile: StudentProfile
    run: AgentRun
    resources: ResourceBundle
    learning_path: LearningPath
    safety: SafetyReview


class CourseContext(BaseModel):
    topic: CourseTopic
    matched_keywords: list[str]


class AssessmentQuestion(BaseModel):
    id: str
    question: str
    answer: str
    knowledge_point: str


class AssessmentSubmission(BaseModel):
    answers: list[AssessmentAnswer]


StudyMode = Literal["course_doc", "mindmap", "quiz", "code", "project"]
QuestionType = Literal["single_choice", "true_false", "fill_blank", "short_answer", "code"]


class LearningProfile(BaseModel):
    user_id: str = "demo-user"
    current_subject: str = "数据结构"
    current_knowledge_point: str = "顺序表"
    learning_goals: list[str] = Field(default_factory=lambda: ["理解核心概念", "完成课程复习"])
    level: str = "入门"
    weak_points: list[str] = Field(default_factory=list)
    common_mistakes: list[str] = Field(default_factory=list)
    mastered: list[str] = Field(default_factory=list)
    stage: str = "入门"
    explanation_preference: str = "例子驱动"
    recent_records: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)


class ConversationSummary(BaseModel):
    id: str
    title: str
    subject: str = "数据结构"
    mode: StudyMode = "course_doc"
    updated_at: str


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class RecommendationItem(BaseModel):
    id: str
    question: str
    mode: StudyMode
    reason: str


class SafetyCheckResult(BaseModel):
    passed: bool
    risk_level: Literal["low", "medium", "high"] = "low"
    notes: list[str] = Field(default_factory=list)


class MindMapNode(BaseModel):
    title: str
    summary: str = ""
    importance: Literal["low", "medium", "high"] = "medium"
    related_topics: list[str] = Field(default_factory=list)
    children: list["MindMapNode"] = Field(default_factory=list)


class QuizQuestion(BaseModel):
    id: str
    question: str
    type: QuestionType
    knowledge_point: str
    difficulty: str
    options: list[str] = Field(default_factory=list)
    answer: str
    explanation: str
    common_mistakes: list[str] = Field(default_factory=list)


class ModeResult(BaseModel):
    mode: StudyMode
    title: str
    content_markdown: str = ""
    mindmap: MindMapNode | None = None
    questions: list[QuizQuestion] = Field(default_factory=list)
    code: str = ""
    analysis: str = ""
    project: dict[str, Any] | None = None


class ChatRequest(BaseModel):
    user_id: str = "demo-user"
    conversation_id: str | None = None
    subject: str = "数据结构"
    mode: StudyMode = "course_doc"
    message: str


class ChatResponse(BaseModel):
    conversation_id: str
    message: ChatMessage
    profile: LearningProfile
    mode_result: ModeResult
    recommendations: list[RecommendationItem]
    safety: SafetyCheckResult


class ProfileUpdateRequest(BaseModel):
    user_id: str = "demo-user"
    updates: dict[str, Any]


class RecommendationRequest(BaseModel):
    user_id: str = "demo-user"
    mode: StudyMode = "course_doc"
    knowledge_point: str | None = None


class QuizGenerateRequest(BaseModel):
    user_id: str = "demo-user"
    knowledge_point: str = "链表"
    difficulty: str = "入门"
    count: int = 5


class QuizGenerateResponse(BaseModel):
    questions: list[QuizQuestion]
    recommendations: list[RecommendationItem]


class QuizSubmitRequest(BaseModel):
    user_id: str = "demo-user"
    question_id: str
    answer: str


class QuizSubmitResponse(BaseModel):
    question_id: str
    is_correct: bool
    correct_answer: str
    explanation: str
    updated_profile: LearningProfile


class MindMapGenerateRequest(BaseModel):
    user_id: str = "demo-user"
    knowledge_point: str = "树"
    scope: Literal["course", "chapter", "knowledge_point"] = "knowledge_point"


class MindMapGenerateResponse(BaseModel):
    mindmap: MindMapNode
    markdown_tree: str


class CodeExplainRequest(BaseModel):
    user_id: str = "demo-user"
    knowledge_point: str = "二叉树遍历"
    language: Literal["Python", "C++"] = "Python"
    code: str | None = None


class CodeExplainResponse(BaseModel):
    language: str
    code: str
    explanation: str
    analysis: str
    variants: list[dict[str, str]]


class ProjectGenerateRequest(BaseModel):
    user_id: str = "demo-user"
    case_name: str = "表达式求值器"
    difficulty: str = "中等"


class ProjectGenerateResponse(BaseModel):
    project: dict[str, Any]
