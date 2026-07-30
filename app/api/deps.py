from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.util.user import decode_access_token
from app.models import Note, Page, User
from app.sql.user import get_user_by_id
from app.sql.page import get_page_for_user
from app.sql.note import get_note_for_user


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


def get_owned_page(
    page_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page:
    page = get_page_for_user(db, page_id, current_user.id)
    if page is None:
        # Deliberately 404, not 403: this also covers "page belongs to
        # someone else", and we don't want to confirm to a caller that a
        # given page_id exists at all if it isn't theirs.
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Page not found")
    return page


def get_owned_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Note:
    note = get_note_for_user(db, note_id, current_user.id)
    if note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note
