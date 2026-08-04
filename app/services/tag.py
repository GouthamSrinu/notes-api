from sqlalchemy.orm import Session

from app.models import Tag
from app.sql.tag import get_tag_by_name, create_tag, list_tags_for_user as sql_list_tags_for_user


def list_tags_for_user(db: Session, user_id: int, search: str | None = None) -> list[Tag]:
    return sql_list_tags_for_user(db, user_id, search)


def get_or_create_tag(db: Session, user_id: int, name: str) -> Tag:
    # This is the whole point of the tag field doubling as its own search/
    # create UI: the caller doesn't need to know in advance whether "name"
    # already exists -- they just always call this, and either the existing
    # tag comes back or a brand new one gets created on the spot.
    existing = get_tag_by_name(db, user_id, name)
    if existing:
        return existing
    return create_tag(db, user_id, name)
