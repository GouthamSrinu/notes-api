from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_owned_note, get_owned_page
from app.core.db import get_db
from app.models import Note, Page, User
from app.schemas import NoteCreate, NoteOut, NoteUpdate, TagAssign
from app.services.note import (
    create_note as create_note_service,
    list_notes_for_page,
    update_note as update_note_service,
    delete_note as delete_note_service,
    assign_tag as assign_tag_service,
    remove_tag as remove_tag_service,
)

router = APIRouter(tags=["notes"])


@router.post(
    "/pages/{page_id}/notes",
    response_model=NoteOut,
    status_code=status.HTTP_201_CREATED,
)
def create_note(
    payload: NoteCreate,
    page: Page = Depends(get_owned_page),
    db: Session = Depends(get_db),
):
    return create_note_service(db, page_id=page.id, **payload.model_dump())


@router.get("/pages/{page_id}/notes", response_model=list[NoteOut])
def list_notes(
    page: Page = Depends(get_owned_page),
    db: Session = Depends(get_db),
):
    return list_notes_for_page(db, page.id)


@router.patch("/notes/{note_id}", response_model=NoteOut)
def update_note(
    payload: NoteUpdate,
    note: Note = Depends(get_owned_note),
    db: Session = Depends(get_db),
):
    updates = payload.model_dump(exclude_unset=True)
    return update_note_service(db, note, updates)


@router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note: Note = Depends(get_owned_note),
    db: Session = Depends(get_db),
):
    delete_note_service(db, note)


@router.post("/notes/{note_id}/tags", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def assign_tag(
    payload: TagAssign,
    note: Note = Depends(get_owned_note),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return assign_tag_service(db, note, current_user, payload.name)


@router.delete("/notes/{note_id}/tags/{tag_id}", response_model=NoteOut)
def remove_tag(
    tag_id: int,
    note: Note = Depends(get_owned_note),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return remove_tag_service(db, note, current_user, tag_id)
