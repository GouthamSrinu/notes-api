from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models import User
from app.schemas import RefactorRequest, RefactorResponse
from app.services.ai import refactor_text

router = APIRouter(prefix="/ai",tags=["ai"])

@router.post("/refactor", response_model= RefactorResponse)
def refactor(
    payload:RefactorRequest,
    current_user: User = Depends(get_current_user),
):
    result = refactor_text(payload.text)
    return RefactorResponse(result=result)