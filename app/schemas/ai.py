from typing import Literal

from pydantic import BaseModel

# The Groq chat models clients may pick from. A Literal (not plain str) so an
# unknown name is rejected with a 422 before it ever reaches Groq, and /docs
# shows the choices as a dropdown.
AiModel = Literal["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"]
# Cheapest per refactor once its reasoning effort is set to low (see
# get_chat_model), with rewrite quality that held up in testing.
DEFAULT_AI_MODEL: AiModel = "openai/gpt-oss-20b"


class RefactorRequest(BaseModel):
    text: str
    model: AiModel = DEFAULT_AI_MODEL


class RefactorResponse(BaseModel):
    result: str
    model: AiModel


class AiModelsResponse(BaseModel):
    models: list[AiModel]
    default: AiModel
