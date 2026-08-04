from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Note, User
from app.sql.note import (
    create_note as sql_create_note,
    list_notes_for_page as sql_list_notes_for_page,
    update_note as sql_update_note,
    delete_note as sql_delete_note,
    add_tag_to_note,
    remove_tag_from_note as sql_remove_tag_from_note,
)
from app.sql.tag import get_tag_for_user
from app.services.tag import get_or_create_tag


def create_note(db: Session, page_id: int, **fields) -> Note:
    return sql_create_note(db, page_id=page_id, **fields)


def list_notes_for_page(db: Session, page_id: int) -> list[Note]:
    return sql_list_notes_for_page(db, page_id)


def update_note(db: Session, note: Note, updates: dict) -> Note:
    return sql_update_note(db, note, updates)


def delete_note(db: Session, note: Note) -> None:
    sql_delete_note(db, note)


def assign_tag(db: Session, note: Note, current_user: User, name: str) -> Note:
    tag = get_or_create_tag(db, current_user.id, name)
    return add_tag_to_note(db, note, tag)


def remove_tag(db: Session, note: Note, current_user: User, tag_id: int) -> Note:
    tag = get_tag_for_user(db, tag_id, current_user.id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found")
    return sql_remove_tag_from_note(db, note, tag)
