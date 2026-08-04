from sqlalchemy.orm import Session

from app.models import Tag


def list_tags_for_user(db: Session, user_id: int, search: str | None = None) -> list[Tag]:
    query = db.query(Tag).filter(Tag.user_id == user_id)
    if search:
        query = query.filter(Tag.name.ilike(f"%{search}%"))
    return query.order_by(Tag.name).all()


def get_tag_by_name(db: Session, user_id: int, name: str) -> Tag | None:
    return db.query(Tag).filter(Tag.user_id == user_id, Tag.name == name).first()


def create_tag(db: Session, user_id: int, name: str) -> Tag:
    tag = Tag(user_id=user_id, name=name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def get_tag_for_user(db: Session, tag_id: int, user_id: int) -> Tag | None:
    return db.query(Tag).filter(Tag.id == tag_id, Tag.user_id == user_id).first()
