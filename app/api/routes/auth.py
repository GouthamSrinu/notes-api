from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import User
from app.schemas import UserCreate, UserOut, Token, LoginRequest
from app.api.deps import get_current_user
from app.services.user import register_user, login_user

router = APIRouter(prefix="/auth",tags=["auth"])

@router.post("/register", response_model=UserOut,status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session=Depends(get_db)):
    return register_user(db, email=payload.email, password=payload.password)

@router.post("/login", response_model=Token)
def login(payload: LoginRequest, db: Session=Depends(get_db)):
    return login_user(db, email=payload.email, password=payload.password)

@router.get("/me",response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user
