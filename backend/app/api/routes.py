from fastapi import APIRouter

from app.agents.assessment_agent import AssessmentAgent
from app.knowledge.repository import CourseRepository
from app.models.schemas import (
    AssessmentReport,
    AssessmentSubmission,
    GenerateRequest,
    GenerateResponse,
)
from app.services.orchestrator import LearningOrchestrator

router = APIRouter(prefix="/api")


@router.get("/course")
def get_course():
    repo = CourseRepository.from_default()
    return {"topics": repo.topics}


@router.post("/profile/chat")
def profile_chat(request: GenerateRequest):
    result = LearningOrchestrator.create_demo().generate(request.message)
    return result.profile


@router.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest):
    return LearningOrchestrator.create_demo().generate(request.message)


@router.post("/assessment/submit", response_model=AssessmentReport)
def submit_assessment(submission: AssessmentSubmission):
    demo = LearningOrchestrator.create_demo().generate("我想复习机器学习，概率基础比较弱。")
    return AssessmentAgent().evaluate(submission.answers, demo.profile)


@router.get("/demo/sample", response_model=GenerateResponse)
def demo_sample():
    return LearningOrchestrator.create_demo().generate("我学过一点 Python，但概率论不好，想两周内复习机器学习，每周 6 小时。")

