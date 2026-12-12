
# Talent Market Scout

A human-in-the-loop AI agent for researching talent markets
and generating evidence-backed hiring recommendations from
real job postings.

## Overview

Hiring teams need reliable information about market demand,
compensation and required skills before launching recruitment
campaigns. Collecting and analysing this information manually
can be time-consuming and inconsistent.

Talent Market Scout aims to simplify this process by turning
a hiring request into a structured market brief.

## Planned Features

- Interpret hiring requests and identify ambiguous requirements.
- Ask clarifying questions and resume execution with user input.
- Generate search plans and retrieve real job postings.
- Broaden searches when available evidence is insufficient.
- Analyse market demand, compensation and skill requirements.
- Generate hiring recommendations with confidence levels.
- Export structured reports in JSON and Markdown.

## Workflow

```mermaid
flowchart TD
    A[Hiring Request] --> B[Validate Request]
    B --> C{Request Clear?}
    C -->|No| D[Clarify and Resume]
    D --> B
    C -->|Yes| E[Search Planning]
    E --> F[Fetch Job Postings]
    F --> G[Filter and Deduplicate]
    G --> H{Enough Evidence?}
    H -->|No, retries available| I[Broaden Search]
    I --> F
    H -->|Yes or retries exhausted| J[Batch Analysis]
    J --> K[Aggregate Statistics]
    K --> L[Generate Market Brief]
    L --> M[JSON and Markdown]
```

The workflow uses explicit graph transitions, bounded search
expansion and human-in-the-loop clarification.

Language models handle semantic interpretation and information
extraction, while deterministic Python functions handle
statistical calculations.

## Technology Stack

| Component | Technology |
| --- | --- |
| Core agent | Python |
| Agent orchestration | LangGraph |
| LLM integration | LangChain |
| Data validation | Pydantic |
| Jobs data | Adzuna API (proposed) |
| Backend | FastAPI |
| Frontend | Next.js, React, TypeScript |
| Testing | Pytest |

The final model and data provider configuration will be
determined after API validation.

## Market Brief

Each generated report is intended to include:

- Market summary
- Job posting volume and employer demand
- Compensation distribution
- Frequently requested skills
- Evidence-backed insights and confidence levels
- Hiring recommendations
- Hiring outlook
- Assumptions and limitations

## Design Principles

- Human intervention where essential information is missing.
- Explicit and traceable agent decisions.
- Reproducible numerical calculations.
- Bounded retries and controlled resource usage.
- Validated structured output.
- Honest communication of uncertainty.
- Separation of model reasoning and deterministic logic.

## Documentation

- [Development Roadmap](ROADMAP.md)
- [Project Requirements](docs/requirements.md)
- [System Architecture](docs/architecture.md)
- [Engineering Decisions](docs/decisions.md)
- [Testing and Evaluation](docs/evaluation.md)

## Getting Started

The project is currently under development.

Environment setup, configuration and execution instructions
will be added once the initial implementation is available.

## Limitations

- Job postings represent a sample of the available market.
- Salary disclosure and data coverage vary across locations.
- Advertised compensation may differ from actual compensation.
- Job postings measure employer demand rather than candidate supply.
- Hiring outlook is a directional estimate, not a guaranteed outcome.

## Development Status

Currently in the planning and initial development stage.

Refer to the development roadmap for implementation progress.
