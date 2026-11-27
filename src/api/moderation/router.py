from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ai.ollama import InvalidModelResponse, ModelUnavailable, classify
from ai.policy import Decision

router = APIRouter()


class ModerationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1)
    temperature: float = Field(default=0, ge=0, le=2)


@router.post("/moderate")
async def moderate(request: ModerationRequest) -> Decision:
    try:
        return await classify(request.text, request.temperature)
    except ModelUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc
    except InvalidModelResponse as exc:
        raise HTTPException(502, str(exc)) from exc
