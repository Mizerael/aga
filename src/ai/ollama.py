import os
from collections.abc import Iterable

from openai import APIConnectionError, APIError, AsyncOpenAI
from openai.types.chat import (
    ChatCompletionMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
)
from openai.types.shared_params.response_format_json_schema import (
    JSONSchema,
    ResponseFormatJSONSchema,
)
from pydantic import ValidationError

from ai.policy import POLICY, Decision


class ModelUnavailable(Exception):
    pass


class InvalidModelResponse(Exception):
    pass


async def classify(text: str, temperature: float) -> Decision:
    try:
        async with AsyncOpenAI(
            base_url=os.environ["MODEL_BASE_URL"],
            api_key=os.environ["MODEL_API_KEY"],
            max_retries=3,
        ) as client:
            messages = create_messages(text=text)
            response = await client.chat.completions.create(
                model=os.environ["MODEL"],
                temperature=temperature,
                messages=messages,
                response_format=configure_format(),
            )
    except APIConnectionError as exc:
        raise ModelUnavailable(
            f"{os.environ['MODEL']} unavailable on {os.environ['MODEL_BASE_URL']}"
        ) from exc
    except APIError as exc:
        raise InvalidModelResponse(f" {os.environ['MODEL']} error") from exc
    try:
        return Decision.model_validate_json(response.choices[0].message.content or "")
    except ValidationError as exc:
        raise InvalidModelResponse("Model response not match schema") from exc


def create_messages(text: str) -> Iterable[ChatCompletionMessageParam]:
    return [
        ChatCompletionSystemMessageParam(role="system", content=POLICY),
        ChatCompletionUserMessageParam(role="user", content=text),
    ]


def configure_format() -> ResponseFormatJSONSchema:
    return ResponseFormatJSONSchema(
        type="json_schema",
        json_schema=JSONSchema(name="decision", schema=Decision.model_json_schema()),
    )
