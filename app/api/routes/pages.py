from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_owned_page
from app.core.db import get_db
from app.models import Page, User
from app.schemas import PageCreate, PageOut, PageUpdate
from app.services.page import (
    create_page as create_page_service,
    list_pages_for_user,
    update_page as update_page_service,
    delete_page as delete_page_service,
)

router = APIRouter(prefix="/pages", tags=["pages"])


@router.post("", response_model=PageOut, status_code=status.HTTP_201_CREATED)
def create_page(
    payload: PageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_page_service(
        db, user_id=current_user.id, title=payload.title, accent_color=payload.accent_color
    )


@router.get("", response_model=list[PageOut])
def list_pages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_pages_for_user(db, current_user.id)


@router.get("/{page_id}", response_model=PageOut)
def get_page(page: Page = Depends(get_owned_page)):
    return page


@router.patch("/{page_id}", response_model=PageOut)
def update_page(
    payload: PageUpdate,
    page: Page = Depends(get_owned_page),
    db: Session = Depends(get_db),
):
    updates = payload.model_dump(exclude_unset=True)
    return update_page_service(db, page, updates)


@router.delete("/{page_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_page(
    page: Page = Depends(get_owned_page),
    db: Session = Depends(get_db),
):
    delete_page_service(db, page)
