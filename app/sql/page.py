from sqlalchemy.orm import Session

from app.models import Page


def create_page(db: Session, user_id: int, title: str) -> Page:
    page = Page(title=title, user_id=user_id)
    db.add(page)
    db.commit()
    db.refresh(page)
    return page


def list_pages_for_user(db: Session, user_id: int) -> list[Page]:
    return db.query(Page).filter(Page.user_id == user_id).order_by(Page.created_at).all()


def get_page_for_user(db: Session, page_id: int, user_id: int) -> Page | None:
    return db.query(Page).filter(Page.id == page_id, Page.user_id == user_id).first()


def update_page_title(db: Session, page: Page, title: str) -> Page:
    page.title = title
    db.commit()
    db.refresh(page)
    return page


def delete_page(db: Session, page: Page) -> None:
    db.delete(page)
    db.commit()
