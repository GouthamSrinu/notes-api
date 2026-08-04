from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PageCreate(BaseModel):
    title: str
    accent_color: str = "#3b82f6"


class PageUpdate(BaseModel):
    title: str | None = None
    accent_color: str | None = None


class PageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    accent_color: str
    created_at: datetime
