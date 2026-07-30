from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.util.user import decode_access_token
from app.models import User
from app.sql.user import get_user_by_id


bearer_schema = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials=Depends(bearer_schema),db:Session=Depends(get_db))->User:
    credentials_exception =HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")
    try:
        payload = decode_access_token(credentials.credentials)
    except Exception:
        raise credentials_exception

    user = get_user_by_id(db, int(payload["sub"]))
    if user is None:
        raise credentials_exception
    return user
