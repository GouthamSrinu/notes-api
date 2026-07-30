from sqlalchemy.orm import Session

from app.models import Page
from app.sql.page import (
    create_page as sql_create_page,
    list_pages_for_user as sql_list_pages_for_user,
    update_page_title as sql_update_page_title,
    delete_page as sql_delete_page,
)


def create_page(db: Session, user_id: int, title: str) -> Page:
    return sql_create_page(db, user_id=user_id, title=title)


def list_pages_for_user(db: Session, user_id: int) -> list[Page]:
    return sql_list_pages_for_user(db, user_id)


def update_page_title(db: Session, page: Page, title: str) -> Page:
    return sql_update_page_title(db, page, title)


def delete_page(db: Session, page: Page) -> None:
    sql_delete_page(db, page)
