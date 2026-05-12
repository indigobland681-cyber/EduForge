from fastapi import APIRouter

from app.models.schemas import QuizGenerateRequest, QuizGenerateResponse, QuizSubmitRequest, QuizSubmitResponse
from app.repositories.sqlite_store import SQLiteStore
from app.services.profile_service import ProfileService
from app.services.quiz_service import QuizService
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/api")


@router.post("/quiz/generate", response_model=QuizGenerateResponse)
def quiz_generate(request: QuizGenerateRequest):
    store = SQLiteStore()
    questions = QuizService(store).generate(request.user_id, request.knowledge_point, request.difficulty, request.count)
    profile = ProfileService(store).get(request.user_id)
    profile.current_knowledge_point = request.knowledge_point
    return QuizGenerateResponse(questions=questions, recommendations=RecommendationService().generate(profile, "quiz"))


@router.post("/quiz/submit", response_model=QuizSubmitResponse)
def quiz_submit(request: QuizSubmitRequest):
    store = SQLiteStore()
    question, is_correct = QuizService(store).submit(request.user_id, request.question_id, request.answer)
    profile = ProfileService(store).mark_quiz_result(request.user_id, question.knowledge_point, is_correct)
    return QuizSubmitResponse(
        question_id=question.id,
        is_correct=is_correct,
        correct_answer=question.answer,
        explanation=question.explanation,
        updated_profile=profile,
    )
