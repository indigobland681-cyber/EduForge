from fastapi import APIRouter

from app.models.schemas import ProjectGenerateRequest, ProjectGenerateResponse
from app.services.project_service import ProjectService

router = APIRouter(prefix="/api")


@router.post("/project/generate", response_model=ProjectGenerateResponse)
def project_generate(request: ProjectGenerateRequest):
    return ProjectService().generate(request.case_name, request.difficulty)
