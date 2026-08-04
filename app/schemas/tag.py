from pydantic import BaseModel, ConfigDict


class TagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class TagAssign(BaseModel):
    # A single field, used for both "search for a tag" (as a query param, see
    # the /tags route) and "assign a tag to a note" (as this body) -- the
    # same string either matches an existing tag or becomes a new one,
    # deliberately with no separate "create tag" step for the user to go
    # through.
    name: str
