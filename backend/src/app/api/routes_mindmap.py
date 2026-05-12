from fastapi import APIRouter

from app.models.schemas import MindMapGenerateRequest, MindMapGenerateResponse
from app.services.mindmap_service import MindMapService

router = APIRouter(prefix="/api")


@router.post("/mindmap/generate", response_model=MindMapGenerateResponse)
def mindmap_generate(request: MindMapGenerateRequest):
    return MindMapService().generate(request.knowledge_point, request.scope)
