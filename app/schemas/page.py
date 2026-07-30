from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PageCreate(BaseModel):
    title: str


class PageUpdate(BaseModel):
    title: str | None = None


class PageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
