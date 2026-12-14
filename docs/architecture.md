# System Architecture

Status: Core agent and full-stack application implemented.
Offline regression and live sample validation completed.
Demo recording and final submission pending.

## 1. Design Overview

The Talent Market Scout Agent is implemented as a stateful
workflow rather than an open-ended conversational agent.

LangGraph manages execution, conditional routing, human
intervention and state transitions.

Google Gemini handles request interpretation, search planning,
tool selection, relevance assessment and information extraction.

Deterministic Python functions handle statistical calculations,
confidence assessment, report generation and validation.

The system separates agent orchestration, external data
collection, market analysis, reporting and application interfaces.

The core workflow is accessible through a command-line
interface and a Next.js dashboard backed by FastAPI.
Both interfaces use the same graph and reporting pipeline.


## 2. High-Level Architecture

```mermaid
flowchart TD
    User[Customer Success Manager]

    CLI[Command Line Interface]
    UI[Next.js Frontend]
    API[FastAPI Backend]

    Graph[LangGraph Agent]
    LLM[Google Gemini]
    Tool[LangChain Jobs Tool]
    Jobs[JSearch API]
    CP[In-Memory Checkpointer]

    Analysis[Market Analysis]
    Report[Validated MarketReport]
    Export[Report Exporters]

    User <--> CLI
    User <--> UI
    UI <--> API

    CLI <--> Graph
    API <--> Graph

    Graph <--> LLM
    Graph <--> Tool
    Tool <--> Jobs
    Graph <--> CP

    Graph --> Analysis
    Analysis --> Report

    Report --> CLI
    Report --> API
    Report --> Export

    Export --> JSON[JSON Report]
    Export --> Markdown[Markdown Report]
```

### Current Technology Stack

| Layer | Technology | Status |
| --- | --- | --- |
| Core language | Python 3.12 | Implemented |
| Agent orchestration | LangGraph | Implemented |
| LLM integration | LangChain | Implemented |
| Language model | Gemini 3.5 Flash-Lite | Implemented |
| Jobs data provider | JSearch by OpenWeb Ninja | Implemented |
| HTTP client | HTTPX | Implemented |
| Data validation | Pydantic | Implemented |
| Configuration | Pydantic Settings | Implemented |
| Checkpointing | LangGraph MemorySaver | Implemented |
| Reporting | JSON and Markdown | Implemented |
| Local interface | CLI | Implemented |
| Backend | FastAPI | Implemented |
| Frontend | Next.js, React, TypeScript | Implemented |

The frontend and backend remain separate from the core agent
so that the workflow can be executed and tested independently.


## 3. Agent Workflow

```mermaid
flowchart TD
    Start([START]) --> Intake[intake]

    Intake --> Clear{Request sufficiently clear?}

    Clear -->|Yes| Plan[plan]
    Clear -->|No, clarification available| Clarify[clarify]
    Clear -->|Clarification limit reached| Failed[failed]

    Clarify -->|Interrupt and resume| Intake

    Plan --> Fetch[fetch]
    Fetch --> Filter[filter]

    Filter --> Enough{Sufficient relevant evidence or execution limit?}

    Enough -->|No| Broaden[broaden]
    Broaden --> Fetch

    Enough -->|Yes| Extract[extract]

    Extract --> Analyse[analyse]
    Analyse --> Report[report]

    Report --> End([END])
    Failed --> End

    Report -.-> Export[Application-level export]
    Export --> JSON[JSON]
    Export --> Markdown[Markdown]
```

The graph is implemented using LangGraph StateGraph with
explicit nodes and conditional edges.

The two primary conditional routing decisions are:

1. Whether the hiring request requires clarification.
2. Whether additional job postings should be collected.

Collection stops when the minimum relevant posting threshold
is satisfied, search expansion attempts are exhausted, the
API request budget is exhausted or a blocking API error occurs.

Information extraction is performed in batches within the
extract node rather than through a separate graph node.

The report node assembles and validates the final report.

File exports are performed by the application layer after
the graph completes.


## 4. Component Responsibilities

| Component | Responsibility |
| --- | --- |
| Intake | Interpret and validate hiring requirements |
| Clarification | Interrupt execution and collect user answers |
| Search planner | Generate constrained search parameters |
| Data collection | Execute model-selected jobs API calls |
| Deduplication | Remove duplicate postings during collection |
| Filtering | Assess role and location relevance |
| Search expansion | Expand titles and posting date windows |
| Extraction | Extract skills and salary information in batches |
| Demand analysis | Calculate posting, employer and recency statistics |
| Compensation analysis | Normalise salaries and calculate distributions |
| Skill analysis | Normalise and aggregate skill observations |
| Confidence analysis | Evaluate evidence count and completeness |
| Report generation | Assemble insights, recommendations and run notes |
| Report validation | Verify evidence references and structural consistency |
| Export | Render the canonical report as JSON and Markdown |

Components are separated into modules and can be tested
independently where practical.


## 5. Graph State

The workflow uses a typed AgentState based on TypedDict.

Pydantic models represent hiring requirements, collected
postings, extracted information and final reports.

| Field | Type | Purpose |
| --- | --- | --- |
| raw_request | str | Original hiring request |
| request | HiringRequest | Interpreted hiring requirements |
| needs_clarification | bool | Whether further user input is required |
| clarification_reason | str | Reason for requesting clarification |
| questions | list[str] | Current clarification questions |
| clarification_rounds | int | Completed clarification attempts |
| clarification_history | list[ClarificationExchange] | Questions and answers |
| search_plan | SearchPlan | Current search parameters |
| search_history | list[dict] | Search execution history |
| search_retry_count | int | Search expansion attempts |
| search_cursors | dict | Pagination state for individual queries |
| jobs_api_calls | int | Attempted jobs API requests |
| postings | list[JobPosting] | Collected unique postings |
| relevant_postings | list[JobPosting] | Postings accepted by relevance filtering |
| relevance_cache | dict[str, bool] | Cached resolved relevance decisions by posting ID |
| extracted_postings | list[PostingExtraction] | Structured per-posting observations |
| market_analysis | MarketAnalysis or None | Combined market statistics |
| report | MarketReport or None | Validated final report |
| assumptions | list[str] | Assumptions recorded during execution |
| warnings | list[str] | Recoverable issues and data limitations |
| errors | list[str] | Execution and processing errors |
| status | Literal | Current execution status |

Clarification history, search history, assumptions, warnings
and errors use additive reducers.

Other state fields are replaced when updated by a node.

Execution status supports:

- processing
- awaiting_clarification
- completed
- failed

The report field remains empty until final report assembly
and validation succeed.


## 6. Human-in-the-Loop

When the intake node identifies an ambiguous request, execution
is routed to the clarification node.

The clarification node uses LangGraph interrupt() to return
questions to the application without completing the run.

An in-memory checkpointer preserves the graph state.

The application submits the user's answers using
Command(resume=...) with the same thread identifier.

The updated request is interpreted and validated again
before execution continues.

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Agent
    participant Checkpointer

    User->>CLI: Submit hiring request
    CLI->>Agent: Invoke graph with thread ID
    Agent->>Agent: Interpret request
    Agent->>Checkpointer: Save state
    Agent-->>CLI: Interrupt with questions
    CLI-->>User: Display clarification questions

    User->>CLI: Submit answers
    CLI->>Agent: Command resume with same thread ID
    Agent->>Checkpointer: Restore state
    Agent->>Agent: Revalidate hiring requirements
    Agent-->>CLI: Continue execution
```

A maximum of three clarification rounds is allowed by default.

If essential hiring information remains unresolved after the
configured limit, execution terminates through the failed node.

Clarification questions and answers are preserved in the
final report's run notes.

The current implementation uses in-memory checkpointing.
State is not preserved across application restarts.
The API uses a session registry and per-thread locks to reject
concurrent resume requests. The local service is single-process
and does not provide authentication or durable session storage.


## 7. Data Collection

JSearch by OpenWeb Ninja is the primary jobs data provider.

Adzuna was initially considered but was replaced because
account approval remained pending during development.

The jobs API is exposed through a LangChain search_jobs tool
and bound to the language model.

The model selects search arguments within the constraints
of the current SearchPlan.

The application validates the selected arguments and
controls the actual HTTP request. Invalid selections are retried
within a bounded attempt budget. If selection fails repeatedly,
the application uses an approved query from the current plan.
Transient HTTP failures receive bounded exponential backoff;
authentication failures and rate limits stop further collection.
Every attempted HTTP request consumes the shared request budget.

```mermaid
flowchart TD
    Plan[Search Plan] --> LLM[Model Selects Tool]
    LLM --> Validate[Validate Tool Arguments]
    Validate -->|Approved| Tool[search_jobs Tool]
    Validate -->|Invalid or unavailable| Recover[Bounded retries and approved-query fallback]
    Recover --> Tool
    Tool --> Client[JSearch Client]
    Client --> API[JSearch API]
    API --> Normalise[Normalise JobPosting Records]
    Normalise --> Date[Local Date Filtering]
    Date --> Dedup[Deduplication]
    Dedup --> State[Update Graph State]
```

### Default Collection Configuration

| Parameter | Default |
| --- | --- |
| Preferred collection target | 100 postings |
| Minimum relevant postings | 30 |
| Maximum API requests per run | 10 |
| Maximum search expansions | 2 |
| Pages per API request | 1 |
| Initial posting date window | 30 days |
| Request timeout | 30 seconds |

The API request budget is shared across the initial search
and all subsequent expansion attempts.

With the default ten-request budget, cumulative request
limits are allocated as follows:

| Search Round | Cumulative API Budget |
| --- | --- |
| Initial search | 4 |
| First expansion | 7 |
| Second expansion | 10 |

Cursor-based pagination is used where continuation cursors
are available.

Repeated cursors are detected to prevent pagination loops.

Deduplication uses provider identifiers and normalised
posting fingerprints.

Raw API responses are converted into provider-independent
JobPosting records before downstream processing.

Available posting identifiers, employer names, descriptions,
dates, compensation fields and source URLs are retained.

Posting date windows are currently enforced locally.

The preferred collection target is not a guarantee of
market coverage. The workflow may complete with fewer
postings once sufficient relevant evidence is available.

Persistent monthly quota tracking is not implemented.


## 8. Search Expansion

When the number of relevant postings is below the configured
minimum, the agent may broaden the search by:

- Including additional relevant job title variants.
- Expanding the accepted posting date window.

The primary requested role is preserved in the search plan.

The original geographical scope and country are retained
during automatic expansion.

Explicit hiring constraints must not be silently relaxed.

| Search Round | Posting Date Window |
| --- | --- |
| Initial search | 30 days |
| First expansion | 60 days |
| Second expansion | 90 days |

Pagination progress is associated with the provider search
query rather than the local posting date window.

Previously discarded older postings are not automatically
recovered when the date window is expanded.

Search expansion is bounded to a maximum of two attempts.

If insufficient evidence remains, the agent generates a
limited-evidence report and records the relevant warnings.


## 9. Market Analysis

The analysis pipeline separates semantic interpretation
from numerical aggregation.

### LLM Responsibilities

- Interpret hiring requirements.
- Generate search plans and title variants.
- Select jobs API tool arguments.
- Assess posting relevance.
- Extract technical and non-technical skills.
- Extract explicitly stated salary information.
- Identify contextual job requirements.

External job descriptions are treated as untrusted data.

Structured extraction results are associated with individual
posting identifiers.

### Deterministic Responsibilities

- Count relevant postings.
- Count and rank identifiable employers.
- Calculate posting recency.
- Measure employer and posting date coverage.
- Normalise skill aliases.
- Count each skill once per posting.
- Calculate skill frequencies.
- Calculate salary disclosure rates.
- Normalise compensation periods.
- Calculate salary medians and quartiles.
- Assign evidence-based confidence levels.
- Generate grounded market insights and recommendations.
- Determine a directional hiring outlook.
- Validate final report consistency.

### Demand Analysis

Demand analysis uses all relevant postings, including
postings for which information extraction is incomplete.

The analysis includes employer counts, common job titles,
seven-day and thirty-day posting activity and data coverage.

These figures describe the collected sample rather than
the total number of vacancies in the labour market.

### Compensation Analysis

Explicit salary information is extracted from posting titles
and descriptions when structured provider data is insufficient.

Available salary evidence is checked against the original
posting text.

Complete valid salary ranges are represented using their
midpoints and normalised to annual compensation.

| Salary Period | Annualisation Factor |
| --- | --- |
| Hourly | 2080 |
| Daily | 260 |
| Weekly | 52 |
| Monthly | 12 |
| Annual | 1 |

Different currencies are analysed separately.

Employer-disclosed compensation is distinguished from
estimated and unverified provider salary information.

Estimated and unverified salaries are excluded from
employer-disclosed salary statistics.

One-sided ranges and observations with unresolved currency
or salary period do not contribute to midpoint statistics.

Median and middle 50% are calculated from the combined
valid annualised salary observations.

Extracted salary evidence must appear in the original posting
text and pass deterministic checks for numeric values, currency,
period and range consistency. Ambiguous or invalid observations
are rejected. This does not independently establish employer
provenance or resolve every contextual salary ambiguity.

### Skill Analysis

Extracted skills are normalised using canonical names
and an explicit alias mapping.

Repeated mentions of a skill within the same posting
contribute only one observation.

Skill percentages use successfully analysed postings
as their denominator.

Extraction coverage is reported separately.

Technical and non-technical skill distributions are
maintained independently. Expanded aliases and deterministic
category resolution prevent the same canonical skill from
appearing in both distributions.

### Confidence Assessment

Confidence is evaluated using deterministic thresholds
based on evidence count and data coverage.

Demand, compensation and skills receive independent
confidence assessments.

Individual skill findings also receive evidence-specific
confidence levels.

Compensation confidence is evaluated separately for
each comparable currency group.

Overall report confidence uses the weakest major
evidence category.

Confidence thresholds are engineering heuristics,
not statistically calibrated confidence intervals.

### Hiring Outlook

The hiring outlook uses relevant posting counts,
identifiable employers and recent hiring activity.

The supported classifications are:

- Favourable
- Competitive
- Hard to fill

Insufficient evidence results in a cautious Competitive
planning classification with Low confidence.

Outlook confidence is capped at Medium because candidate
availability is not measured directly.

The classification is directional and does not establish
actual hiring difficulty or time-to-hire.


## 10. Batch Processing

Large posting collections are divided into configurable
batches for relevance assessment and information extraction.

The default batch size is 20 postings.

Each extraction batch returns structured results
associated with individual posting identifiers.

Application-level validation checks returned identifiers
and rejects duplicate or unknown extraction records.

Valid results from completed batches are retained if
other batches fail. Missing or invalid structured results are
retried within a bounded recovery budget, targeting unresolved
posting IDs. Resolved relevance decisions are cached across
search expansions; unresolved postings remain eligible for retry.

Aggregations are calculated from the combined underlying
observations rather than individual batch statistics.

Salary medians, quartiles and percentages are not
calculated by averaging batch-level results.

### Validation

Batch processing was tested using 225 synthetic postings
and mocked structured LLM responses.

| Batch Size | Number of Batches | Result |
| --- | --- | --- |
| 20 | 12 | Passed |
| 50 | 5 | Passed |

Both configurations produced consistent demand,
compensation, skill and confidence statistics.

This validates application batching and aggregation
behaviour, not live model accuracy on 225 postings.

Batch processing is currently sequential.

Parallel processing using LangGraph Send remains
a potential future improvement.


## 11. Structured Output

Pydantic models define the structure of the agent's
intermediate and final data.

### Primary Schemas

| Schema | Purpose |
| --- | --- |
| HiringRequest | Interpreted hiring requirements |
| ClarificationResult | Intake interpretation and questions |
| ClarificationExchange | Clarification questions and answers |
| SearchQuery | Individual search parameters |
| SearchPlan | Constrained search strategy |
| JobPosting | Normalised posting data |
| RelevanceResult | Per-posting relevance decision |
| RelevanceBatch | Structured relevance results |
| SalaryExtraction | Extracted compensation evidence |
| PostingExtraction | Per-posting salary and skill observations |
| ExtractionBatch | Structured extraction results |
| DemandAnalysis | Demand and employer statistics |
| CompensationAnalysis | Compensation statistics and observations |
| SkillsAnalysis | Skill distributions and evidence |
| MarketConfidence | Evidence-based confidence assessments |
| MarketAnalysis | Combined market analysis |
| MarketInsight | Customer-facing market finding |
| HiringRecommendation | Evidence-backed hiring guidance |
| HiringOutlook | Directional hiring classification |
| EvidenceReference | Reference to an original posting |
| RunNotes | Execution history and limitations |
| MarketReport | Canonical final report |

The final MarketReport contains:

- Brief market summary.
- Demand, compensation and skill insights.
- Confidence levels and supporting evidence counts.
- Job title, compensation and skill recommendations.
- One hiring outlook classification and its rationale.
- Supporting market statistics.
- Clarification history and assumptions.
- Search history and execution metrics.
- Warnings, errors and limitations.
- Supporting posting references.

### Report Validation

The final validation layer verifies:

- Required insight categories.
- Required recommendation categories.
- Allowed outlook and confidence values.
- Evidence identifier validity.
- Evidence count consistency.
- Demand and evidence registry consistency.
- Run notes and analysis count consistency.
- Skill frequency calculations.

Structural validation does not independently establish
the semantic accuracy of upstream model extractions.

### Export

JSON is the canonical report representation.

Markdown is rendered from the same validated MarketReport
object to ensure consistent findings across both formats.

Both formats are written using UTF-8 encoding.

The exporters do not invoke the language model.

Local execution outputs are stored separately from
the final submission samples.


## 12. Application Interface

### Implemented Interface

The command-line interface currently supports:

- Interactive hiring request input.
- Direct requests through command-line arguments.
- Clarification and native graph resumption.
- Market summary and insight display.
- Hiring recommendations and outlook display.
- Execution statistics and warnings.
- JSON and Markdown exports.

Example:

```bash
python -m src.cli
```

```bash
python -m src.cli --request "Data Analyst, Bangalore"
```

```bash
python -m src.cli --request "Data Analyst, Bangalore" --output outputs/test-run
```

### Implemented Web Interface

The application consists of a Next.js frontend
and a FastAPI backend.

The backend exposes the existing graph without
duplicating the market analysis logic.

Implemented API endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /health | Backend health check |
| POST | /api/runs | Start an agent execution |
| POST | /api/runs/{id}/resume | Submit clarification answers |
| GET | /api/runs/{id} | Retrieve execution state |
| GET | /api/runs/{id}/report | Retrieve the structured report |
| GET | /api/runs/{id}/download | Download a report |

The frontend supports:

- Hiring request submission.
- Processing state.
- Interactive clarification.
- Completed market report.
- Failure messages and recovery guidance.
- Report downloads.
- Demand, compensation and skill visualizations.
- Searchable evidence registry and detailed run notes.

The core agent remains executable without
the frontend or backend. The API supports native pause and resume
using the same thread ID, validates inputs and exposes completed
reports and downloads. Unknown sessions and invalid execution
transitions return appropriate HTTP errors.

Local frontend linting, TypeScript checks and production build
passed. Mocked API and browser clarification tests passed; native
clarification was also demonstrated in a genuine CLI run. A final
live browser clarification run has not been verified.


## 13. Failure Handling

The workflow supports partial-evidence completion
where meaningful analysis remains possible.

| Failure | Current Behaviour |
| --- | --- |
| API authentication failure | Stop further collection and record the error |
| API rate limit | Stop further collection and use available evidence |
| API timeout or transient failure | Bounded exponential backoff within the shared request budget |
| Invalid model-selected search query | Retry selection, then use an approved plan query |
| Empty results | Attempt bounded search expansion |
| Insufficient relevant postings | Generate a limited-evidence report |
| API budget exhausted | Proceed using available evidence |
| Missing salary data | Withhold unsupported salary statistics and recommendations |
| Invalid salary evidence | Reject the extracted salary observation |
| Unknown model-generated posting ID | Reject the invalid identifier |
| Missing extraction results | Retry unresolved IDs, preserve valid results and report incomplete coverage |
| Malformed structured output | Bounded structured recovery in extraction, relevance and intake where implemented |
| Vague user response | Revalidate and request further clarification |
| Clarification limit reached | Terminate with a failed execution status |
| Large posting collection | Process using configurable batches |
| Invalid final report | Return a failed status and validation error |
| File export failure | Report the application-level export error |

Bounded search expansion and API request limits
prevent uncontrolled collection loops.

Warnings, errors and limitations are preserved in
the final report when report generation succeeds.

Recovery for incomplete model responses and transient API
failures is covered by offline regression tests. Live samples
also demonstrated recovery from temporary Gemini errors and
invalid query selection. Centralized LLM pacing and model fallback
are not implemented; provider outages can still prevent extraction.
Initial search planning failures may terminate a run.

Partial results must not be presented as comprehensive
market measurements.


## 14. Security Considerations

- Store API credentials in environment variables.
- Keep model and jobs provider credentials server-side.
- Exclude local secrets from version control.
- Validate hiring inputs and tool arguments.
- Restrict model-driven tool execution.
- Treat retrieved job descriptions as untrusted data.
- Do not execute instructions embedded in job postings.
- Reject unknown model-generated evidence identifiers.
- Isolate graph execution using unique thread identifiers.
- Escape external text embedded in Markdown.
- Restrict rendered source links to HTTP and HTTPS schemes.

Checkpoint deserialisation uses an explicit allowlist
of trusted application schema classes.

Strict checkpoint deserialisation has been validated
during end-to-end integration testing.

The current in-memory checkpoint implementation does not
provide persistent session storage or user authentication.

A public deployment will additionally require appropriate
access controls, usage limits, secret protection and safe
frontend rendering of external content.

Unique thread identifiers alone are not a substitute
for authentication or authorisation.


## 15. Known Design Limitations

### Final Validation Summary

Across development, 27 distinct offline suites passed, with
targeted suites rerun after the final intake and search selection
changes. Both genuine CLI submission samples passed automated
schema, evidence-reference and export consistency checks.

| Metric | Clear request | Ambiguous request |
| --- | --- | --- |
| Collected postings | 57 | 55 |
| Relevant and analysed postings | 37 | 50 |
| Clarification rounds | 0 | 1 |
| Jobs API calls | 7 | 7 |
| Search expansions | 1 | 1 |
| Comparable salary observations | 3 | 2 |
| Overall confidence | Low | Low |

Both runs achieved complete extraction coverage and source URL
coverage, but neither reached the preferred collection target of
100. Source URL presence does not establish semantic accuracy or
independent verification of the salary disclosures. The clear
sample predates the final search selection recovery patch.

### Remaining Limitations

- Jobs API coverage may not represent the entire market.
- Search result ordering and availability may vary.
- Duplicate detection may not identify every syndicated posting.
- Relevance decisions are cached per run, but model classification can still be inaccurate.
- Model responses can omit or return incorrect posting identifiers.
- Skill alias coverage is incomplete.
- LLM extraction may misclassify technical or non-technical skills.
- Salary statistics may be affected by disclosure bias.
- Salary validation is conservative; contextual provenance and independent source verification remain limited.
- Salary samples may include seniority variation and concentrated employer representation.
- One-sided or incomplete salary observations reduce benchmark coverage.
- Previously discarded older postings are not recovered automatically.
- Sequential model calls may increase total execution latency.
- Confidence thresholds are heuristic rather than calibrated.
- Job postings measure employer demand, not candidate supply.
- Hiring outlook does not establish actual hiring difficulty.
- In-memory checkpoints do not survive application restarts.
- Centralized LLM rate limiting and persistent monthly quota enforcement are not implemented.

These limitations are documented rather than concealed
through estimated or invented market evidence.


## 16. Future Improvements

### Reliability Improvements

- Centralized LLM request pacing and retry backoff.
- Stronger salary provenance tracking and contextual validation.
- Additional skill alias coverage and labelled semantic extraction evaluations.
- Broader failure and adversarial input testing.

### Application Improvements

- Persistent checkpoint storage.
- Search plan approval before data collection.
- Parallel batch execution using LangGraph Send.
- Additional jobs data providers.
- Model fallback.
- Token usage and API cost monitoring.
- Persistent quota tracking.
- User preferences and authenticated execution sessions.

Future improvements should be prioritised according to
assessment requirements, reliability and development time.

The existing core agent remains usable independently
of these enhancements.
