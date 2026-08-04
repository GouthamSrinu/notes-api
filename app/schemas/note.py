from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.tag import TagOut


class NoteCreate(BaseModel):
    title: str = ""
    content: str = ""
    accent_color: str = "#3b82f6"
    x: float = 0
    y: float = 0
    width: float = 240
    height: float = 200


# Every field here is optional, unlike NoteCreate -- an update might just be
# "the user dragged the note" (only x/y changed) or just "the user edited the
# text" (only content changed). We don't want to force every PATCH request
# to resend all five fields.
class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    accent_color: str | None = None
    x: float | None = None
    y: float | None = None
    width: float | None = None
    height: float | None = None


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    page_id: int
    title: str
    content: str
    accent_color: str
    x: float
    y: float
    width: float
    height: float
    tags: list[TagOut] = []
    created_at: datetime
    updated_at: datetime | None = None
