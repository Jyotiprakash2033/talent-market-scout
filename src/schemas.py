
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# Hiring request schemas


class HiringRequest(BaseModel):
    """Structured representation of the user's hiring requirements."""

    role: str | None = None
    location: str | None = None
    country_code: str | None = None
    seniority: str | None = None

    work_mode: Literal[
        "remote", "hybrid", "onsite", "any"
    ] | None = None

    currency: str | None = None
    additional_details: str | None = None


class ClarificationResult(BaseModel):
    """Result of interpreting and validating a hiring request."""

    request: HiringRequest
    needs_clarification: bool

    questions: list[str] = Field(
        default_factory=list,
        max_length=3,
    )

    assumptions: list[str] = Field(default_factory=list)
    reason: str = ""


class ClarificationExchange(BaseModel):
    """Record of a clarification interaction."""

    questions: list[str]
    answers: str


# Search planning schemas


class SearchQuery(BaseModel):
    """Parameters for an individual job search."""

    title: str = Field(min_length=1)
    location: str = Field(min_length=1)

    country_code: str = Field(
        min_length=2,
        max_length=2,
    )

    days: int = Field(default=30, ge=1)


class SearchPlan(BaseModel):
    """Collection of queries used to research a hiring market."""

    queries: list[SearchQuery] = Field(min_length=1)
    target_postings: int = Field(ge=1)
    rationale: str

    assumptions: list[str] = Field(default_factory=list)


# Job posting schemas


class JobPosting(BaseModel):
    """Provider-independent representation of a job posting."""

    id: str = Field(min_length=1)
    title: str = Field(min_length=1)

    company: str | None = None
    location: str | None = None
    description: str = ""

    salary_min: float | None = None
    salary_max: float | None = None
    currency: str | None = None

    salary_period: Literal[
        "hourly",
        "daily",
        "weekly",
        "monthly",
        "annual",
        "unknown",
    ] = "unknown"

    salary_is_predicted: bool | None = None

    created_at: datetime | None = None
    source_url: str | None = None
    source: str = "adzuna"

    employment_type: str | None = None

# Relevance assessment schemas

class RelevanceResult(BaseModel):
    """Relevance assessment of an individual posting."""

    posting_id: str
    relevant: bool
    reason: str


class RelevanceBatch(BaseModel):
    """Structured relevance assessments for a batch."""

    results: list[RelevanceResult]