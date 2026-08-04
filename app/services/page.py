from sqlalchemy.orm import Session

from app.models import Page
from app.sql.page import (
    create_page as sql_create_page,
    list_pages_for_user as sql_list_pages_for_user,
    update_page as sql_update_page,
    delete_page as sql_delete_page,
)


def create_page(db: Session, user_id: int, title: str, accent_color: str) -> Page:
    return sql_create_page(db, user_id=user_id, title=title, accent_color=accent_color)


def list_pages_for_user(db: Session, user_id: int) -> list[Page]:
    return sql_list_pages_for_user(db, user_id)


def update_page(db: Session, page: Page, updates: dict) -> Page:
    return sql_update_page(db, page, updates)


def delete_page(db: Session, page: Page) -> None:
    sql_delete_page(db, page)
