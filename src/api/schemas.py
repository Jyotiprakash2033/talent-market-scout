
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from src.schemas import MarketReport


RunStatus = Literal[
    "processing",
    "awaiting_clarification",
    "completed",
    "failed",
]


class StartRunRequest(BaseModel):

    request: str = Field(
        min_length=1,
        max_length=2000,
    )

    @field_validator("request")
    @classmethod
    def validate_request(cls, value: str) -> str:

        value = value.strip()

        if not value:
            raise ValueError("Hiring request cannot be empty.")

        return value


class ResumeRunRequest(BaseModel):

    answer: str = Field(
        min_length=1,
        max_length=4000,
    )

    @field_validator("answer")
    @classmethod
    def validate_answer(cls, value: str) -> str:

        value = value.strip()

        if not value:
            raise ValueError("Clarification answer cannot be empty.")

        return value


class ClarificationResponse(BaseModel):

    questions: list[str] = Field(
        min_length=1,
        max_length=3,
    )

    reason: str = ""

    round: int = Field(ge=0)


class RunResponse(BaseModel):

    thread_id: str

    status: RunStatus

    clarification: ClarificationResponse | None = None

    report: MarketReport | None = None

    warnings: list[str] = Field(default_factory=list)

    errors: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):

    status: Literal["ok"] = "ok"

    service: str = "talent-market-scout"

    version: str = "0.1.0"
