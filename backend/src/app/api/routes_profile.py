from fastapi import APIRouter

from app.models.schemas import LearningProfile, ProfileUpdateRequest
from app.repositories.sqlite_store import SQLiteStore
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/api")


@router.get("/profile/{user_id}", response_model=LearningProfile)
def get_profile(user_id: str):
    return ProfileService(SQLiteStore()).get(user_id)


@router.post("/profile/update", response_model=LearningProfile)
def update_profile(request: ProfileUpdateRequest):
    return ProfileService(SQLiteStore()).apply_updates(request.user_id, request.updates)
