from typing import get_args

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models import User
from app.schemas import AiModel, AiModelsResponse, DEFAULT_AI_MODEL, RefactorRequest, RefactorResponse
from app.services.ai import refactor_text

router = APIRouter(prefix="/ai",tags=["ai"])


@router.get("/models", response_model=AiModelsResponse)
def list_models(current_user: User = Depends(get_current_user)):
    return AiModelsResponse(models=list(get_args(AiModel)), default=DEFAULT_AI_MODEL)


@router.post("/refactor", response_model= RefactorResponse)
def refactor(
    payload:RefactorRequest,
    current_user: User = Depends(get_current_user),
):
    result = refactor_text(payload.text, payload.model)
    return RefactorResponse(result=result, model=payload.model)
