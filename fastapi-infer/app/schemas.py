from pydantic import BaseModel
from typing import Optional


class InferenceRequest(BaseModel):
    prompt: str


class InferenceResponse(BaseModel):
    npc_name: str
    dialogue: str


def response_schema_json():
    return InferenceResponse.schema_json()
