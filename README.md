# Talent Market Scout

A human-in-the-loop AI agent for researching talent markets
and generating evidence-backed hiring recommendations from
real job postings.

Built with LangGraph, LangChain, Google Gemini and JSearch.


## Overview

Hiring teams need reliable information about market demand,
compensation and required skills before launching recruitment
campaigns.

Collecting and analysing this information manually can be
time-consuming and inconsistent.

Talent Market Scout turns a natural-language hiring request
into a structured market brief. It clarifies ambiguous
requirements, retrieves relevant job postings, analyses
market evidence and generates practical hiring recommendations.

The workflow combines language model reasoning with
deterministic statistical calculations.


## Features

- Natural-language hiring request interpretation.
- Human-in-the-loop clarification with native pause and resume.
- Model-driven jobs API tool calling.
- Search planning, pagination and posting deduplication.
- Relevance filtering and bounded search expansion.
- Batched information extraction.
- Demand, compensation and skill analysis.
- Evidence-based confidence assessment.
- Hiring recommendations and directional hiring outlook.
- Validated JSON and Markdown reports.
- Interactive command-line interface and web dashboard.
- FastAPI endpoints for starting, resuming and exporting runs.
- Bounded structured-output recovery, relevance caching and approved-query fallback.
- Transient jobs API retry handling and numerical salary evidence validation.
- Configurable API request budgets.
- Partial-evidence reporting and limitation disclosure.


## Architecture

The agent is implemented as an explicit LangGraph StateGraph
with typed state, conditional routing and checkpointing.

```mermaid
flowchart TD
    Start([Start]) --> Intake[Intake]
    Intake --> Clear{Request clear?}

    Clear -->|Yes| Plan[Search planning]
    Clear -->|No| Clarify[Clarification]
    Clear -->|Clarification limit reached| Failed[Failed]

    Clarify -->|Interrupt and resume| Intake

    Plan --> Fetch[Fetch and deduplicate]
    Fetch --> Filter[Relevance filtering]

    Filter --> Enough{Enough evidence or limit reached?}

    Enough -->|No| Broaden[Broaden search]
    Broaden --> Fetch

    Enough -->|Yes| Extract[Batched extraction]

    Extract --> Analyse[Market analysis]
    Analyse --> Report[Validated report]

    Report --> End([End])
    Failed --> End

    Report -.-> Export[Application-level export]
    Export --> JSON[JSON]
    Export --> Markdown[Markdown]
```

### Human-in-the-Loop

Ambiguous hiring requests trigger a native LangGraph interrupt.

The agent asks targeted clarification questions and resumes
the same execution thread using Command(resume=...).

An in-memory checkpointer preserves execution state while
the agent waits for user input.

### Market Analysis

The language model is responsible for:

- Hiring request interpretation.
- Search planning and tool selection.
- Posting relevance classification.
- Skill and compensation extraction.

Deterministic Python functions are responsible for:

- Posting and employer counts.
- Posting recency.
- Salary normalisation and statistics.
- Skill normalisation and frequencies.
- Confidence assessment.
- Hiring recommendations and outlook.
- Final report validation.

This separation improves numerical reproducibility and
reduces unsupported statistical claims.


## Technology Stack

| Component | Technology |
| --- | --- |
| Core language | Python 3.12 |
| Agent orchestration | LangGraph |
| LLM integration | LangChain |
| Language model | Gemini 3.5 Flash-Lite |
| Jobs data | JSearch by OpenWeb Ninja |
| HTTP client | HTTPX |
| Data validation | Pydantic |
| Configuration | Pydantic Settings |
| Checkpointing | LangGraph MemorySaver |
| Local interface | CLI |
| Report formats | JSON and Markdown |
| Testing | Python assertions, Pytest |
| Backend | FastAPI |
| Frontend | Next.js, React, TypeScript, Tailwind CSS |


## Project Structure

```text
talent-market-scout/
├── src/
│   ├── analysis/
│   ├── api/
│   ├── nodes/
│   ├── prompts/
│   ├── reporting/
│   ├── tools/
│   ├── utils/
│   ├── cli.py
│   ├── config.py
│   ├── graph.py
│   ├── llm.py
│   ├── schemas.py
│   └── state.py
├── frontend/
├── samples/
│   ├── clear_request/
│   └── ambiguous_request/
├── scripts/
├── docs/
│   ├── architecture.md
│   ├── decisions.md
│   ├── evaluation.md
│   ├── requirements.md
│   └── technical-writeup.md
├── .env.example
├── .gitignore
├── requirements.txt
├── ROADMAP.md
└── README.md
```

| Directory | Responsibility |
| --- | --- |
| src/api | Backend routes and session management |
| frontend | Interactive web dashboard |
| samples | Two verified live report pairs |
| src/nodes | Agent workflow nodes |
| src/tools | External jobs API integration |
| src/prompts | Language model instructions |
| src/analysis | Deterministic market analysis |
| src/reporting | Report composition, validation and export |
| src/utils | Shared processing utilities |
| scripts | Component and integration tests |
| docs | Technical documentation and evaluation |


## Getting Started

### Prerequisites

- Python 3.12
- Git
- Google Gemini API key
- JSearch API key from OpenWeb Ninja
- Node.js 22 and pnpm 11 for the optional web interface (tested with Node.js 22.23.5 and pnpm 11.13.1)

External API usage is subject to provider quotas and
applicable charges.


### 1. Clone the Repository

```bash
git clone https://github.com/Jyotiprakash2033/talent-market-scout.git
cd talent-market-scout
```


### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```


### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```


### 4. Configure Environment Variables

Copy the example configuration.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Add your own API credentials to the .env file.

```dotenv
LLM_PROVIDER=google
LLM_MODEL=gemini-3.5-flash-lite
GOOGLE_API_KEY=your_google_api_key

JOBS_PROVIDER=jsearch
JSEARCH_API_KEY=your_jsearch_api_key
```

API credentials must not be committed to version control.

Refer to .env.example for the complete supported
configuration.


### 5. Run the Web Application (Optional)

The CLI works independently of the web interface. For the dashboard,
start the backend from the repository root with the virtual environment
activated.

Windows PowerShell:

```powershell
$env:LANGGRAPH_STRICT_MSGPACK="true"
python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
```

Linux or macOS:

```bash
LANGGRAPH_STRICT_MSGPACK=true python -m uvicorn src.api.app:app --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root:

```powershell
cd frontend
Copy-Item .env.example .env.local
pnpm.cmd install --frozen-lockfile
pnpm.cmd dev
```

On Linux or macOS, use `cp .env.example .env.local` and `pnpm`
instead of `pnpm.cmd`.

The frontend configuration should contain:

```dotenv
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Open http://localhost:3000. The backend health endpoint is
http://127.0.0.1:8000/health and interactive API documentation is
http://127.0.0.1:8000/docs.

Submit a hiring request, answer clarification questions if requested,
and inspect the resulting market report, evidence and downloads.
The backend uses in-memory sessions; keep it running during clarification.
Credentials belong only in the root `.env`, never in frontend configuration.

### Backend API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Health check |
| POST | `/api/runs` | Start a run with a hiring request |
| POST | `/api/runs/{id}/resume` | Submit clarification answers |
| GET | `/api/runs/{id}` | Retrieve run status |
| GET | `/api/runs/{id}/report` | Retrieve the completed report |
| GET | `/api/runs/{id}/download?format=json` | Download JSON (`markdown` also supported) |

Run locally with a single backend worker. The current application has no
authentication or persistent session storage and is not intended for
unrestricted public hosting without additional safeguards.

## Usage

### Interactive Mode

```bash
python -m src.cli
```

Enter a hiring request when prompted.

Example:

```text
Enter your hiring request: Data Analyst, Bangalore
```

The agent interprets the request, gathers relevant
job postings and generates a market report.


### Direct Request

```bash
python -m src.cli --request "Data Analyst, Bangalore"
```


### Ambiguous Request

```bash
python -m src.cli --request "Engineer, Texas"
```

The agent pauses and asks clarification questions when
essential hiring requirements are ambiguous.

Interaction from the final live sample:

```text
Request: Engineer, Texas

Clarification:
- What job role are you looking to hire for?

Response:
Senior Software Engineer in Austin, Texas, United States. Any work arrangement is acceptable. Use USD for compensation.
```

The workflow resumes using the same thread identifier.

Actual clarification questions may vary depending on
the request and model response.


### Custom Report Directory

```bash
python -m src.cli --request "Data Analyst, Bangalore" --output outputs/data-analyst-bangalore
```

The generated directory contains:

```text
outputs/data-analyst-bangalore/
├── report.json
└── report.md
```

When no output directory is specified, the CLI creates
a timestamped execution directory under outputs/.

Running again with the same explicit output directory
may overwrite existing report files.


## Configuration

The agent supports configurable execution limits.

| Setting | Default |
| --- | --- |
| Preferred collection target | 100 postings |
| Minimum relevant postings | 30 |
| Maximum search expansions | 2 |
| Maximum clarification rounds | 3 |
| Jobs API request budget | 10 per run |
| Initial posting date window | 30 days |
| Batch size | 20 postings |
| Request timeout | 30 seconds |
| Jobs API retries | 2 |
| Structured LLM recovery retries | 2 |

Search expansion may introduce relevant title variants
and extend the local posting date window.

Original geographical constraints are preserved.

The workflow can complete with fewer than the preferred
number of postings when sufficient evidence is available
or collection limits are reached.

Configuration is loaded from environment variables.
See .env.example for supported settings.


## Market Report

Each generated report contains six main categories
of market information.

| Section | Contents |
| --- | --- |
| Brief summary | Concise overview of the observed market |
| Market insights | Demand, compensation and skill findings |
| Hiring recommendations | Suggested title, compensation and priority skills |
| Hiring outlook | Favourable, Competitive or Hard to fill |
| Supporting statistics | Detailed numerical market analysis |
| Run notes | Clarification history, assumptions and limitations |

Supporting posting references are also included.

JSON is the canonical structured representation.

Markdown is rendered from the same validated report.


### Compensation Methodology

Complete comparable salary ranges are represented
using their midpoints and normalised to annual values.

The report calculates:

- Median annualised salary midpoint.
- 25th and 75th percentiles.
- Employer-disclosed salary coverage.
- Comparable salary observation counts.

Different currencies are analysed separately rather than converted.
Extracted salary evidence is checked against source text and parsed
numerical values, currency and pay period before acceptance.

Estimated and unverified provider salaries are excluded
from employer-disclosed salary statistics.

Unsupported numerical salary recommendations are withheld
when compensation evidence is insufficient.


### Skill Methodology

Skills are extracted from job postings and mapped to
canonical names using explicit normalisation rules.

Each canonical skill is counted at most once per posting.
Category conflicts are resolved consistently before aggregation.

Skill frequencies use successfully analysed postings
as their denominator.

Extraction coverage is reported separately.


### Confidence

Each market insight includes a confidence level
and supporting evidence count.

| Confidence | Interpretation |
| --- | --- |
| High | Stronger evidence support and coverage |
| Medium | Partial evidence requiring appropriate caveats |
| Low | Limited evidence suitable for directional use only |

Confidence thresholds are deterministic engineering
heuristics based on evidence counts and completeness.

They are not statistically calibrated probabilities
of factual correctness.


### Hiring Outlook

The agent returns exactly one directional classification:

- Favourable
- Competitive
- Hard to fill

The classification considers observed posting volume,
identifiable employers and recent hiring activity.

It does not directly measure available candidate supply
or predict actual time-to-hire.


## Sample Reports

The repository includes two genuine live runs generated on 14 December
2026 using Gemini and JSearch. They can be reviewed without API keys.

| Sample | JSON | Markdown |
| --- | --- | --- |
| Data Analyst, Bangalore | [JSON](samples/clear_request/report.json) | [Report](samples/clear_request/report.md) |
| Engineer, Texas (clarified to Senior Software Engineer, Austin) | [JSON](samples/ambiguous_request/report.json) | [Report](samples/ambiguous_request/report.md) |

| Metric | Clear request | Ambiguous request |
| --- | ---: | ---: |
| Collected postings | 57 | 55 |
| Relevant postings | 37 | 50 |
| Identifiable employers | 36 | 45 |
| Successfully analysed | 37 | 50 |
| Extraction coverage | 100% | 100% |
| Clarification rounds | 0 | 1 |
| Jobs API calls | 7 | 7 |
| Search expansions | 1 | 1 |
| Comparable salary observations | 3 | 2 |
| Salary disclosure | 8.11% | 4.00% |
| Hiring outlook | Competitive | Hard to fill |
| Overall confidence | Low | Low |

Both report pairs passed schema validation, evidence consistency,
JSON/Markdown consistency, execution budgets and clarification history
checks. All 87 relevant postings have source URLs recorded; source page
contents were not independently verified. Both runs missed the preferred
100-posting collection target but exceeded the minimum relevant threshold.
The clear sample was generated before the final tool-selection recovery patch.

The low compensation confidence reflects sparse disclosures and differences
in seniority. Both comparable Austin observations are from one employer.
The agent therefore withholds numerical hiring budget recommendations.
The saved reports are historical sample outputs, not current market benchmarks.

## Testing

Run the controlled component tests from the repository root.

```bash
python -m scripts.test_routing
python -m scripts.test_report
python -m scripts.test_exporters
python -m scripts.test_clarification_sessions
python -m scripts.test_search_selection
python -m scripts.test_salary_validation
python -m scripts.test_batch_processing
python -m scripts.test_api_retry
python -m scripts.test_extraction_recovery
python -m scripts.test_relevance_cache
python -m scripts.test_api
python -m scripts.test_api_reports
```

These tests validate conditional routing, report
composition, evidence consistency and export behaviour.


For frontend validation, run from `frontend/` after installing dependencies:

```powershell
pnpm.cmd exec eslint .
pnpm.cmd exec tsc --noEmit
pnpm.cmd build
```

Use `pnpm` on Linux or macOS. These checks and the production build
passed during development. A fresh repository-wide regression run after
the final reliability patch remains part of the delivery audit.

### Live Integration Test

Windows PowerShell:

```powershell
$env:LANGGRAPH_STRICT_MSGPACK = "true"
python -m scripts.test_acquisition
```

Linux or macOS:

```bash
LANGGRAPH_STRICT_MSGPACK=true python -m scripts.test_acquisition
```

The live integration test uses a reduced collection
target and a maximum budget of three jobs API requests.

Valid API credentials are required.

The test performs actual language model and jobs API
requests and consumes provider quota.


### Current Validation Results

Across development and reliability validation, 27 distinct offline test
suites passed. Targeted regression tests were rerun after the final
intake and search-selection fixes. This is a cumulative result, not a
claim that all 27 suites were rerun together after the last patch.

Additional coverage includes 29 numerical salary validation checks,
structured recovery, relevance caching, API retry budgets, backend run
isolation and clarification session behaviour. A live clear-request
browser run and mocked browser clarification/resumption were verified;
live clarification was verified via CLI.

| Component | Result |
| --- | --- |
| Conditional routing | 7 checks passed |
| Information extraction | 6 checks passed in latest run |
| Demand analysis | 8 checks passed |
| Compensation analysis | 9 checks passed |
| Skill analysis | 9 checks passed |
| Confidence assessment | 9 checks passed |
| Report schemas | 8 checks passed |
| Market insights | 9 checks passed |
| Recommendations and outlook | 10 checks passed |
| Report exporters | 9 checks passed |
| Final report assembly | 10 checks passed |
| Final end-to-end integration | 10 checks passed |

Large-dataset processing was validated using 225 synthetic
postings and mocked structured model responses.

The final live integration test collected 18 unique
postings, identified 15 relevant postings and successfully
analysed all 15.

Checkpoint restoration and both report export formats
were validated.

These results establish functional integration and
controlled calculation correctness, not general model
extraction accuracy.

Detailed results and outstanding tests are documented in
[Testing and Evaluation](docs/evaluation.md).


## Known Limitations

- Retrieved postings represent a market sample rather than
  the total number of available vacancies.
- Search results and language model outputs may vary
  between executions.
- Salary disclosure and data coverage vary across markets.
- Advertised compensation may differ from actual pay.
- Salary evidence is numerically validated against extracted quotes,
  but contextual interpretation and independent source verification
  remain limited; original quotes are not exported in full.
- Incomplete structured model responses may reduce
  available evidence.
- Skill alias coverage is incomplete.
- Relevance caching reduces repeated classification within a run,
  but model decisions can still differ between runs.
- Bounded retries recover some transient failures; provider outages
  and rate limits can still lead to incomplete reports or failed runs.
- Centralised LLM pacing and persistent quota management are not implemented.
- Sequential batch processing may increase latency.
- Confidence thresholds are heuristic.
- Job postings measure employer demand, not candidate supply.
- Hiring outlook is directional rather than predictive.
- In-memory checkpoints do not survive application restarts.
- The local web application does not provide authentication or shared
  state across backend workers.
- Broader labelled semantic evaluation and adversarial-input testing
  remain outstanding.
- External API quotas constrain achievable sample size.


## Design Principles

- Human intervention where essential information is missing.
- Explicit and traceable agent decisions.
- Reproducible numerical calculations.
- Bounded search expansion and resource usage.
- Validated structured output.
- Honest communication of uncertainty.
- Separation of semantic extraction and statistical logic.
- Preservation of usable evidence during partial failures.


## Documentation

- [Development Roadmap](ROADMAP.md)
- [Project Requirements](docs/requirements.md)
- [System Architecture](docs/architecture.md)
- [Engineering Decisions](docs/decisions.md)
- [Testing and Evaluation](docs/evaluation.md)
- [Technical Write-up](docs/technical-writeup.md)


## Development Status

The core agent, market analysis pipeline, report generation, CLI and
local web application are implemented. Representative reliability tests
and both required live sample runs have passed. The final repository
and secret audit, public-access verification, demo recording and
submission remain separate delivery tasks.

Optional deployment, search plan approval, parallel LangGraph Send
processing, persistent checkpoints and long-term preferences are deferred.
See the [Development Roadmap](ROADMAP.md) for implementation progress
and [Testing and Evaluation](docs/evaluation.md) for remaining validation.
