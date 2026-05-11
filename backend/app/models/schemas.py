from typing import Literal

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
