from fastapi import APIRouter

from app.models.schemas import RecommendationRequest
from app.repositories.sqlite_store import SQLiteStore
from app.services.profile_service import ProfileService
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/api")


@router.post("/recommendations")
def recommendations(request: RecommendationRequest):
    profile = ProfileService(SQLiteStore()).get(request.user_id)
    if request.knowledge_point:
        profile.current_knowledge_point = request.knowledge_point
    return {"items": RecommendationService().generate(profile, request.mode)}
