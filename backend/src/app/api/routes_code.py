from fastapi import APIRouter

from app.models.schemas import CodeExplainRequest, CodeExplainResponse
from app.services.code_service import CodeService

router = APIRouter(prefix="/api")


@router.post("/code/explain", response_model=CodeExplainResponse)
def code_explain(request: CodeExplainRequest):
    return CodeService().explain(request.knowledge_point, request.language, request.code)
