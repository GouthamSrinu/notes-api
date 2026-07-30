from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import Token
from app.sql.user import get_user_by_email, create_user
from app.util.user import hash_password, verify_password, create_access_token


def register_user(db: Session, email: str, password: str) -> User:
    existing = get_user_by_email(db, email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    return create_user(db, email=email, hashed_password=hash_password(password))


def login_user(db: Session, email: str, password: str) -> Token:
    user = get_user_by_email(db, email)
    if user:
        if verify_password(password, user.hashed_password):
            token = create_access_token(subject=str(user.id))
            return Token(access_token=token)
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
