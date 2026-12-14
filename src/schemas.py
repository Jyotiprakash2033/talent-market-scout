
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


class SalaryExtraction(BaseModel):
    """Explicit compensation information extracted from a posting."""

    salary_min: float | None = Field(default=None, gt=0)

    salary_max: float | None = Field(default=None, gt=0)

    currency: str | None = None

    salary_period: Literal[
        "hourly",
        "daily",
        "weekly",
        "monthly",
        "annual",
        "unknown",
    ] = "unknown"

    source: Literal[
        "title",
        "description",
    ]

    evidence_text: str = Field(min_length=1)



# Extraction schemas

class PostingExtraction(BaseModel):
    """Structured market information from one job posting."""

    posting_id: str

    technical_skills: list[str] = Field(
        default_factory=list
    )

    non_technical_skills: list[str] = Field(
        default_factory=list
    )

    salary: SalaryExtraction | None = None


class ExtractionBatch(BaseModel):
    """Structured information extracted from a batch."""

    results: list[PostingExtraction]


# Demand analysis schemas

class EmployerCount(BaseModel):
    employer: str
    posting_count: int = Field(ge=1)


class TitleCount(BaseModel):
    title: str
    posting_count: int = Field(ge=1)


class DemandAnalysis(BaseModel):
    total_relevant_postings: int = Field(ge=0)

    unique_employers: int = Field(ge=0)

    postings_with_employer: int = Field(ge=0)

    employer_coverage_pct: float = Field(ge=0, le=100)

    top_employers: list[EmployerCount] = Field(
        default_factory=list
    )

    common_titles: list[TitleCount] = Field(
        default_factory=list
    )

    postings_last_7_days: int = Field(ge=0)

    postings_last_30_days: int = Field(ge=0)

    postings_with_date: int = Field(ge=0)

    posting_date_coverage_pct: float = Field(
        ge=0,
        le=100,
    )

    analysis_timestamp: datetime



class SalaryObservation(BaseModel):
    posting_id: str

    currency: str

    annual_min: float = Field(gt=0)

    annual_max: float = Field(gt=0)

    annual_midpoint: float = Field(gt=0)

    source: Literal[
        "provider",
        "title",
        "description",
    ]

    estimated: bool | None = None

# Compensation analysis schemas

class SalaryStatistics(BaseModel):
    currency: str

    sample_size: int = Field(ge=1)

    minimum: float
    maximum: float

    median: float

    percentile_25: float
    percentile_75: float


class CompensationAnalysis(BaseModel):
    total_relevant_postings: int = Field(ge=0)

    postings_with_disclosed_salary: int = Field(ge=0)

    disclosure_rate_pct: float = Field(
        ge=0, le=100
    )

    valid_salary_observations: int = Field(ge=0)

    estimated_salary_observations: int = Field(ge=0)

    unverified_salary_observations: int = Field(ge=0)

    statistics: list[SalaryStatistics] = Field(
        default_factory=list
    )

    observations: list[SalaryObservation] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )


# Skills analysis schemas

class SkillFrequency(BaseModel):
    skill: str

    posting_count: int = Field(ge=1)

    percentage: float = Field(ge=0, le=100)

    evidence_ids: list[str] = Field(
        default_factory=list
    )


class SkillsAnalysis(BaseModel):
    total_relevant_postings: int = Field(ge=0)

    analysed_postings: int = Field(ge=0)

    extraction_coverage_pct: float = Field(
        ge=0, le=100
    )

    postings_with_skills: int = Field(ge=0)

    unique_technical_skills: int = Field(ge=0)

    unique_non_technical_skills: int = Field(ge=0)

    technical_skills: list[SkillFrequency] = Field(
        default_factory=list
    )

    non_technical_skills: list[SkillFrequency] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )


# Confidence assessment schemas

class ConfidenceAssessment(BaseModel):
    level: Literal["High", "Medium", "Low"]

    evidence_count: int = Field(ge=0)

    coverage_pct: float = Field(ge=0, le=100)

    reason: str


class CompensationConfidence(BaseModel):
    currency: str

    assessment: ConfidenceAssessment


class MarketConfidence(BaseModel):
    demand: ConfidenceAssessment

    compensation: list[CompensationConfidence] = Field(
        default_factory=list
    )

    skills: ConfidenceAssessment

    overall: ConfidenceAssessment


# Market analysis schemas
class MarketAnalysis(BaseModel):
    """Combined market analysis result."""

    demand: DemandAnalysis

    compensation: CompensationAnalysis

    skills: SkillsAnalysis

    confidence: MarketConfidence

    limitations: list[str] = Field(
        default_factory=list
    )


# Report schemas

class EvidenceReference(BaseModel):
    """Reference to an original job posting."""

    posting_id: str

    title: str

    company: str | None = None

    location: str | None = None

    source_url: str | None = None

    created_at: datetime | None = None

    source: str


class MarketInsight(BaseModel):
    """Evidence-backed market finding."""

    category: Literal[
        "demand",
        "compensation",
        "skills",
    ]

    title: str

    finding: str

    confidence: Literal[
        "High",
        "Medium",
        "Low",
    ]

    evidence_count: int = Field(ge=0)

    evidence_ids: list[str] = Field(
        default_factory=list
    )


class HiringRecommendation(BaseModel):
    """Actionable recommendation for the hiring team."""

    category: Literal[
        "job_title",
        "compensation",
        "skills",
    ]

    recommendation: str

    rationale: str

    confidence: Literal[
        "High",
        "Medium",
        "Low",
    ]

    evidence_count: int = Field(ge=0)

    evidence_ids: list[str] = Field(
        default_factory=list
    )


class HiringOutlook(BaseModel):
    """Directional hiring outlook."""

    classification: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill",
    ]

    reason: str

    confidence: Literal[
        "High",
        "Medium",
        "Low",
    ]

    limitations: list[str] = Field(
        default_factory=list
    )


class RunNotes(BaseModel):
    """Traceable record of agent execution."""

    original_request: str

    clarification_history: list[
        ClarificationExchange
    ] = Field(default_factory=list)

    assumptions: list[str] = Field(
        default_factory=list
    )

    search_history: list[dict] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )

    errors: list[str] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )

    total_collected_postings: int = Field(ge=0)

    relevant_postings: int = Field(ge=0)

    analysed_postings: int = Field(ge=0)

    jobs_api_calls: int = Field(ge=0)

    search_expansions: int = Field(
        ge=0,
        le=2,
    )

    llm_model: str

    jobs_provider: str


class MarketReport(BaseModel):
    """Canonical final talent market report."""

    schema_version: Literal["1.0"] = "1.0"

    generated_at: datetime

    hiring_request: HiringRequest

    brief_summary: str = Field(min_length=1)

    market_insights: list[MarketInsight] = Field(
        min_length=3
    )

    hiring_recommendations: list[
        HiringRecommendation
    ] = Field(min_length=3)

    hiring_outlook: HiringOutlook

    market_analysis: MarketAnalysis

    run_notes: RunNotes

    evidence: list[EvidenceReference] = Field(
        default_factory=list
    )
