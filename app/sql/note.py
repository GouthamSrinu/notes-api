from sqlalchemy.orm import Session

from app.models import Note, Page, Tag


def create_note(db: Session, page_id: int, **fields) -> Note:
    note = Note(page_id=page_id, **fields)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def list_notes_for_page(db: Session, page_id: int) -> list[Note]:
    return db.query(Note).filter(Note.page_id == page_id).all()


def get_note_for_user(db: Session, note_id: int, user_id: int) -> Note | None:
    return (
        db.query(Note)
        .join(Page, Note.page_id == Page.id)
        .filter(Note.id == note_id, Page.user_id == user_id)
        .first()
    )


def update_note(db: Session, note: Note, updates: dict) -> Note:
    for field, value in updates.items():
        setattr(note, field, value)
    db.commit()
    db.refresh(note)
    return note


def delete_note(db: Session, note: Note) -> None:
    db.delete(note)
    db.commit()


def add_tag_to_note(db: Session, note: Note, tag: Tag) -> Note:
    if tag not in note.tags:
        note.tags.append(tag)
        db.commit()
        db.refresh(note)
    return note


def remove_tag_from_note(db: Session, note: Note, tag: Tag) -> Note:
    if tag in note.tags:
        note.tags.remove(tag)
        db.commit()
        db.refresh(note)
    return note
