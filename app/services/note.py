from sqlalchemy.orm import Session

from app.models import Note
from app.sql.note import (
    create_note as sql_create_note,
    list_notes_for_page as sql_list_notes_for_page,
    update_note as sql_update_note,
    delete_note as sql_delete_note,
)


def create_note(db: Session, page_id: int, **fields) -> Note:
    return sql_create_note(db, page_id=page_id, **fields)


def list_notes_for_page(db: Session, page_id: int) -> list[Note]:
    return sql_list_notes_for_page(db, page_id)


def update_note(db: Session, note: Note, updates: dict) -> Note:
    return sql_update_note(db, note, updates)


def delete_note(db: Session, note: Note) -> None:
    sql_delete_note(db, note)
