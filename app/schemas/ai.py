from pydantic import BaseModel

class RefactorRequest(BaseModel):
    text: str


class RefactorResponse(BaseModel):
    result: str