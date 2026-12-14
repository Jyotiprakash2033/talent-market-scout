# Engineering Decisions

This document records important technical decisions made during
the development of the Talent Market Scout Agent.

Decisions may change as implementation progresses and new
constraints are discovered.

Status:
- Accepted: Decision finalised.
- Proposed: Requires validation.
- Superseded: Replaced by a later decision.

An accepted decision does not necessarily indicate that every
associated implementation task has been completed.


## ADR-001: Agent Orchestration

Status: Accepted

### Decision

Use LangGraph StateGraph with an explicit typed state.

Implement the workflow as a single stateful agent with
controlled execution and conditional routing.

### Alternatives

- Linear LangChain pipeline
- Custom Python state machine
- Unrestricted autonomous agent
- Multi-agent architecture

### Rationale

The workflow requires conditional routing, human intervention,
checkpointing and controlled search expansion.

LangGraph provides these capabilities directly and satisfies
the assessment requirements.

A single stateful agent is sufficient for the current problem.

### Trade-offs

- More initial setup than a linear pipeline.
- Requires careful management of state transitions.
- Avoids unnecessary multi-agent communication overhead.

### Implementation

The graph contains explicit intake, clarification, planning,
collection, filtering, expansion, extraction, analysis,
report generation and failure-handling nodes.

Both conditional routing decisions have been implemented
and validated.


## ADR-002: Programming Language and Frameworks

Status: Accepted

### Decision

Use Python 3.12 for the core agent and FastAPI for the
backend.

Use Next.js, React and TypeScript for the frontend.

Maintain a standalone command-line interface.

### Alternatives

- Python with Streamlit
- Full-stack TypeScript
- Command-line interface only

### Rationale

Python provides a mature ecosystem for LLM integration,
data processing and agent orchestration.

FastAPI provides typed request validation and separates
the agent from the application interface.

Next.js provides flexibility for building an interactive
market research interface.

These technologies also align with the target engineering role.

### Trade-offs

- Separate frontend and backend environments.
- Additional integration and deployment effort.
- A simpler interface remains a fallback if time is limited.

### Implementation Status

The Python core agent and command-line interface are
implemented and validated.

FastAPI and Next.js integration are implemented. The backend
exposes run creation, clarification resumption, status, report
and download endpoints. The frontend supports request entry,
clarification, market analysis, evidence inspection and exports.

The frontend production build, ESLint and TypeScript checks
passed. The core agent remains independently executable.


## ADR-003: Jobs Data Provider

Status: Accepted

### Initial Decision

Adzuna was initially selected because it was recommended
in the assessment and provided structured job search data.

### Problem

Adzuna account approval remained pending during development.

Waiting for approval risked delaying the core implementation
and required live sample runs.

### Revised Decision

Use JSearch by OpenWeb Ninja as the primary jobs data provider.

Retain provider-independent JobPosting schemas so that
additional providers can be integrated later.

### Alternatives Considered

- Continue waiting for Adzuna approval
- JSearch
- Jooble
- Multiple jobs data providers

### Rationale

- Working API access without waiting for Adzuna approval.
- Validated search connectivity for India and the United States.
- Availability of job descriptions, employer names,
  posting dates and source URLs.
- Cursor-based pagination.
- Free-tier quota sufficient for controlled development.

### Validation Results

Initial connectivity tests:

- Bangalore search: HTTP 200, 10 postings.
- Austin search: HTTP 200, 10 postings.
- Pagination test: 10 postings on the first page and
  7 on the second page.
- No overlapping posting IDs in the pagination test.
- Posting normalisation completed successfully.

Subsequent live agent executions successfully generated
complete market reports from JSearch data.

### Trade-offs

- Development plan limited to 200 requests per month.
- Search results may contain geographically irrelevant jobs.
- Structured salary fields were missing in all 20 postings
  examined during initial connectivity tests.
- Compensation extraction may require analysing job titles
  and descriptions.
- Retrieved postings represent a market sample rather than
  the total number of open vacancies.

### Implementation

Use the JSearch search-v2 endpoint with API-key
authentication and cursor-based pagination.

Separate the provider-specific HTTP client from the
LangChain tool and downstream analysis components.


## ADR-004: LLM Provider and Model

Status: Accepted

### Decision

Use Google Gemini with gemini-3.5-flash-lite
as the primary language model.

Access the model through LangChain's
ChatGoogleGenerativeAI integration.

### Rationale

- Validated API connectivity.
- Supports structured Pydantic output.
- Supports model-driven tool calling.
- Suitable for repeated extraction and classification.
- Reduces development and integration overhead.

### Validation

- Basic model invocation passed.
- Structured output validation passed.
- Mock tool calling passed.
- Live jobs API tool calling passed.
- Request interpretation and relevance filtering passed.
- Information extraction completed in live agent runs.

### Trade-offs

- Model output may vary between executions.
- Provider availability and rate limits affect execution.
- Structured output failures require bounded recovery.
- Model extraction errors may affect downstream statistics.

### Implementation

The model is accessed through a shared model factory.

Model configuration is loaded from environment-backed
application settings.

Live testing encountered transient service failures and rate
limits. Bounded recovery retained valid results; an earlier
ambiguous run completed without successful extraction. The final
ambiguous sample recovered from provider errors and analysed all
50 relevant postings. Centralised LLM rate limiting and retry
backoff remain future improvements.

The language model does not independently calculate
final market statistics or generate numerical salary
recommendations.


## ADR-005: Human-in-the-Loop and Checkpointing

Status: Accepted

### Decision

Use LangGraph interrupt() and Command(resume=...)
with thread-based checkpointing.

Use an in-memory MemorySaver checkpointer for the
initial implementation.

Limit clarification to three rounds by default.

### Alternatives

- Restart the entire workflow after clarification
- Manually persist and reconstruct execution state
- Database-backed checkpointing from the beginning

### Rationale

Native interrupts allow execution to pause and resume
without restarting the entire graph.

In-memory checkpointing is sufficient for initial
development and local demonstrations.

### Implementation

The clarification node returns targeted questions through
a native LangGraph interrupt.

The application resumes execution with the same thread ID.

Clarification questions and answers are retained in state
and included in the final report.

Unresolved essential requirements cause execution to fail
after the configured clarification limit.

### Validation

Ambiguous request detection, interruption and same-thread
resumption were successfully tested during core development.

Final report checkpoint restoration has also passed
end-to-end integration testing. Both CLI and API use native
interrupts and same-thread resumption. The API maintains a
thread registry and per-session locks to reject concurrent
resume requests and invalid execution states.

The final ambiguous CLI sample required one clarification round.
The web clarification flow was validated with controlled fixtures;
a full live browser clarification run was not repeated.

### Trade-offs

- In-memory state is lost after application restarts.
- Multiple backend workers do not share local checkpoint state.
- Persistent storage may be required for deployment.


## ADR-006: Model-Driven Tool Calling

Status: Accepted

### Decision

Expose the jobs API as a LangChain tool bound to the model.

The model selects search arguments while application code
validates and executes the tool calls.

### Alternatives

- Direct API calls using fixed search parameters
- Unrestricted model-controlled API access

### Rationale

Different hiring requests require different search strategies.

Model-driven tool calling provides flexibility while
application-level validation ensures predictable execution.

### Implementation

The model selects search arguments within the current
validated SearchPlan.

Application code controls allowed arguments, continuation
cursors, request budgets and HTTP execution.

Invalid or unsupported tool arguments are rejected before
execution. Model selection is retried within a bounded attempt
limit with corrective feedback. If attempts are exhausted,
the application selects an approved query from the current plan.
The normal path remains model-driven. Cursor corrections and
provider failures are recorded in run notes.

Retrieved postings are converted into a consistent
JobPosting schema.

### Validation

Both mock tool calling and live model-selected
jobs API execution passed.

### Trade-offs

- Additional model calls may increase latency and cost.
- Generated search arguments may require correction.
- Tool execution requires explicit resource limits.
- Transient HTTP failures are retried within the shared API budget.
- Approved-query fallback reduces model dependence when selection fails.


## ADR-007: Hybrid Market Analysis

Status: Accepted

### Decision

Use the LLM for semantic interpretation and extraction.

Use deterministic Python functions for numerical aggregation,
confidence assessment and final report composition.

### LLM Responsibilities

- Hiring request interpretation
- Search planning and tool argument selection
- Posting relevance assessment
- Technical and non-technical skill extraction
- Unstructured compensation interpretation
- Contextual job requirement extraction

### Python Responsibilities

- Posting deduplication
- Posting and employer counts
- Posting recency calculations
- Skill normalisation and frequency aggregation
- Salary normalisation and disclosure calculations
- Median and quartile calculations
- Confidence threshold evaluation
- Market summary and insight composition
- Hiring recommendations and outlook
- Report and evidence validation

### Alternatives

- Perform all analysis using an LLM
- Perform all analysis using rule-based extraction
- Allow unrestricted LLM-generated report prose

### Rationale

Language models handle variations in natural language well,
but numerical calculations need to be reproducible.

Separating extraction from aggregation reduces the risk
of hallucinated market statistics.

Generating final findings directly from calculated statistics
prevents the report layer from inventing new numerical claims.

### Trade-offs

- Requires additional intermediate schemas.
- Extraction errors can still affect downstream statistics.
- Normalisation rules require maintenance.
- Template-based reports may have less linguistic variety
  than freely generated prose.


## ADR-008: Batch Processing

Status: Accepted

### Decision

Process postings in batches using configurable batch sizes.

Use sequential execution and merge structured per-posting
extraction results.

The default batch size is 20 postings.

### Alternatives

- Process all postings in one model request
- Parallel processing using LangGraph Send
- Process each posting individually

### Rationale

Batching controls context usage and reduces the risk
of truncated model responses.

Sequential processing provides a simpler baseline for
debugging and validating aggregation.

### Important Constraint

Aggregate the underlying observations rather than
averaging batch-level medians, quartiles or percentages.

Preserve valid results when individual batches fail. Structured
response recovery validates identifiers, rejects duplicate and
unknown records, and retries only unresolved identifiers, with
up to two retries by default. Relevance decisions are cached
across expansion rounds to avoid reclassifying known postings.

### Validation

Processed 225 synthetic postings using mocked
structured model responses.

| Batch Size | Batches | Result |
| --- | --- | --- |
| 20 | 12 | Passed |
| 50 | 5 | Passed |

Both configurations produced consistent demand,
compensation, skill and confidence statistics.

This validates application batching and aggregation
behaviour rather than live extraction accuracy at
this dataset size.

### Trade-offs

- Sequential execution may increase total latency.
- Smaller batches increase the number of model calls.
- Parallel execution requires additional rate-limit handling.
- Final batch size calibration remains open.


## ADR-009: Search Expansion Strategy

Status: Accepted

### Decision

Use bounded search expansion when the number of relevant
postings is insufficient.

Default configuration:

- Preferred collection target: 100 postings.
- Minimum relevant posting threshold: 30.
- Maximum search expansion attempts: 2.
- Initial posting date window: 30 days.
- First expanded window: 60 days.
- Second expanded window: 90 days.

Preserve the original location, country and explicit
hiring requirements during expansion.

Introduce relevant alternative job titles and retain
pagination progress across search rounds.

### Alternatives

- Accept initial results without expansion.
- Continue searching until the target is reached.
- Automatically expand all search parameters.

### Rationale

Controlled expansion improves evidence coverage without
allowing unbounded execution or silently changing
hiring requirements.

### Implementation

Provider search identifiers use title, location and
country code independently of local date filters.

The date window is enforced locally rather than
transmitted to the provider.

Previously discarded older postings are not automatically
recovered during search expansion.

Reaching the preferred raw posting target must not
prevent further expansion when relevant evidence is
insufficient and execution budget remains.

### Validation

Both expansion attempts passed controlled tests.

A third expansion attempt was successfully blocked.

Integrated testing confirmed bounded execution and
completion with partial evidence.

Live production runs exceeded the minimum relevant
posting threshold.

Pagination, bounded acquisition and termination routing have
passed controlled regression tests. Both final live samples
used one expansion and seven jobs API calls, producing 37
and 50 relevant postings respectively.

### Trade-offs

- Broader searches may introduce irrelevant postings.
- Additional searches consume API quota.
- Older postings may reduce evidence freshness.
- Some requests will remain evidence-limited.


## ADR-010: Compensation Normalisation

Status: Accepted

### Decision

Represent complete salary ranges using their midpoints.

Normalise comparable compensation observations to
annual values using documented annualisation factors.

| Period | Factor |
| --- | ---: |
| Hourly | 2080 |
| Daily | 260 |
| Weekly | 52 |
| Monthly | 12 |
| Annual | 1 |

Calculate median and middle 50% using inclusive
linear interpolation for percentiles.

Analyse currencies separately without introducing
an external exchange-rate dependency.

Prefer explicitly disclosed compensation over
provider-estimated salary information.

Exclude estimated and unverified provider salaries
from employer-disclosed salary statistics.

### Alternatives

- Analyse salary minimums and maximums separately.
- Analyse each payment period independently.
- Convert all currencies using an external exchange API.
- Use an external salary estimation service.

### Rationale

Deterministic calculations make compensation statistics
reproducible and independently verifiable.

Separating salary provenance reduces the risk of
presenting estimated compensation as observed pay.

### Implementation

Salary evidence extracted from posting titles and
descriptions is checked against the source text. The quoted
evidence must match a source substring, and deterministic parsing
checks explicit currency, payment period and numerical bounds
against the extracted values. Ambiguous or inconsistent evidence
is rejected rather than converted into an unsupported estimate.

Valid observations are normalised to annual values.

Observations with unknown currency, unknown salary period
or incomplete ranges are excluded from comparable
midpoint statistics.

Employer-disclosed salary coverage is reported separately
from comparable salary sample size.

Numerical hiring recommendations require at least
Medium compensation confidence.

### Validation

All nine compensation analysis tests passed, covering:

- Median and quartile calculations.
- Salary annualisation.
- Salary disclosure rates.
- Invalid and incomplete observations.
- Currency separation.
- Salary provenance separation.
- Explicit salary prioritisation.
- Empty datasets.
- Single-value percentiles.

Live runs correctly withheld unsupported numerical
salary recommendations.

### Trade-offs

- Annualisation assumes standard full-time working hours.
- Advertised compensation may differ from actual pay.
- Midpoints hide variation within individual salary ranges.
- One-sided ranges cannot contribute to midpoint statistics.
- Low disclosure may prevent reliable recommendations.
- Different currencies cannot be directly compared.

### Known Limitations

Deterministic numerical validation is implemented and covered
by 29 salary evidence tests. Contextual interpretation remains
a limitation: a matching substring may omit surrounding qualifiers,
and source pages have not been independently verified.

The final Bangalore sample contains three comparable INR
observations and the Austin sample contains two comparable USD
observations. Both have Low compensation confidence. The samples
include seniority variation, and both Austin salary observations
come from the same employer. Neither report recommends a
numerical hiring budget.

Salary evidence and original values are retained during
processing, but complete original evidence text is not
currently included in the exported report.

Missing compensation must not be replaced with
invented values.


## ADR-011: Confidence and Evidence

Status: Accepted

### Decision

Assign High, Medium and Low confidence using
deterministic evidence thresholds.

Evaluate demand, compensation and skills independently.

Consider both supporting observation counts and
evidence coverage.

Use the weakest major evidence category to determine
overall report confidence.

### Implementation

Thresholds are implemented in src/analysis/confidence.py.

| Analysis | High: Count | High: Coverage | Medium: Count | Medium: Coverage |
| --- | ---: | ---: | ---: | ---: |
| Demand | 50 | 80% | 15 | 50% |
| Compensation | 20 | 40% | 5 | 15% |
| Skills | 50 | 90% | 15 | 70% |
| Individual skill | 20 | 90% | 5 | 70% |

Both count and coverage requirements must be satisfied
for a confidence level.

Otherwise, the next lower level is evaluated.

Coverage is defined independently for each category:

- Demand: minimum of employer and posting date coverage.
- Compensation: comparable observations in the currency
  group divided by total relevant postings.
- Skills: successfully analysed postings divided by
  total relevant postings.
- Individual skill: overall extraction coverage, combined
  with the number of postings mentioning that skill.

Missing comparable compensation evidence reduces
overall report confidence to Low.

Each confidence assessment includes its level,
supporting evidence count, coverage and reason.

### Rationale

A large sample does not necessarily provide strong
evidence when the underlying data is incomplete.

Deterministic thresholds make confidence assignments
reproducible and independently verifiable.

### Validation

All nine confidence analysis tests passed.

Live runs also demonstrated conservative confidence
assignments when salary evidence was limited.

### Trade-offs

- Thresholds are heuristic and have not been
  statistically calibrated.
- Overall confidence may be conservative when one
  evidence category is incomplete.
- Confidence measures evidence support and completeness,
  not the probability that a claim is correct.
- Confidence does not measure candidate availability.


## ADR-012: Hiring Outlook

Status: Accepted

### Decision

Generate a directional hiring outlook using observed
posting volume, identifiable employers and recent
posting activity.

Return exactly one of:

- Favourable
- Competitive
- Hard to fill

Include a supporting reason, confidence level
and explicit limitations.

Compensation and skill evidence inform separate hiring
recommendations rather than the current outlook classifier.

### Alternatives

- Treat posting volume as a direct measure of hiring difficulty
- Use an external labour market scoring product
- Allow the LLM to assign an unrestricted outlook

### Implementation

The classification rules are implemented in
src/reporting/outlook.py.

| Classification | Condition |
| --- | --- |
| Competitive, Low confidence | Demand confidence is Low |
| Hard to fill | At least 50 relevant postings, 25 identifiable employers and 50% recent activity |
| Favourable | At most 5 identifiable employers and less than 25% recent activity |
| Competitive | Remaining cases |

The recent activity ratio is calculated as postings
published within seven days divided by postings
with valid dates.

The insufficient-evidence rule is evaluated first.

All other classifications have a maximum confidence
of Medium.

### Rationale

Job postings provide evidence of employer demand but
do not directly measure available candidate supply.

The outlook should support planning without claiming
certainty about actual hiring difficulty.

### Validation

All three classifications and insufficient-evidence
handling passed controlled tests.

The final Bangalore report produced a Competitive outlook.
The final Austin report produced Hard to fill, based on 50
relevant postings, 45 employers and 60.71% recent activity
among dated postings. Both are directional sample-based
classifications, not measurements of candidate scarcity.

### Trade-offs

- Cannot reliably estimate time-to-hire.
- Cannot measure candidate scarcity directly.
- Limited retrieved evidence may not represent competition
  throughout the wider market.
- Thresholds are provisional engineering heuristics
  rather than an empirically calibrated prediction model.

Competitive is a cautious planning default when
evidence is insufficient, not a confirmed measurement
of market competitiveness.


## ADR-013: Structured Output and Export

Status: Accepted

### Decision

Generate the final market brief using a Pydantic
MarketReport schema.

Treat validated JSON as the canonical report format
and render Markdown from the same MarketReport object.

### Alternatives

- Generate free-form Markdown directly
- Generate JSON and Markdown independently
- Parse structured fields from free-text model responses

### Rationale

Schema validation ensures consistent report structure.

Rendering both formats from the same validated data
prevents inconsistencies between outputs.

### Implementation

The report contains:

- Brief market summary.
- Demand, compensation and skill insights.
- Supporting evidence counts and confidence levels.
- Hiring recommendations.
- One directional hiring outlook.
- Detailed supporting statistics.
- Clarification history and run notes.
- Assumptions, warnings, errors and limitations.
- Supporting posting references.

Cross-field validation checks evidence identifiers,
counts, required categories and consistency between
analysis results and run notes.

The report node sets completed status only after
successful report assembly and validation.

JSON and Markdown exporters are executed by the
application layer after graph completion.

Both formats use UTF-8 encoding.

### Validation

- Report schema tests: 8 passed.
- Market insight tests: 9 passed.
- Recommendation and outlook tests: 10 passed.
- Report exporter tests: 9 passed.
- Final report assembly tests: 10 passed.
- Final end-to-end integration tests: 10 passed.

Earlier live CLI executions successfully generated both formats.
The two final submission samples passed schema, evidence, count,
execution-budget and JSON/Markdown consistency verification.
All 87 relevant posting references contain source URLs.

### Trade-offs

- Requires explicit schema definitions.
- Structural validity does not guarantee factual accuracy.
- Report grounding depends on upstream extraction quality.
- Markdown is a human-readable representation rather
  than a complete replacement for the canonical JSON.


## ADR-014: Security and Secret Management

Status: Accepted

### Decision

Store API credentials in environment variables.

Keep external API calls and model credentials within
the Python application or backend.

Treat retrieved job descriptions as untrusted input.

### Implementation

- Validate hiring requests and tool arguments.
- Restrict model-selected tool execution.
- Reject unknown model-generated posting identifiers.
- Use unique thread identifiers for graph execution.
- Escape external text when rendering Markdown.
- Restrict rendered source links to HTTP and HTTPS.
- Exclude credentials and confidential assessment
  documents from the public repository.

### Rationale

The application interacts with external services and
processes third-party text.

Retrieved content must not be allowed to override
agent instructions or trigger unauthorised tool calls.

### Trade-offs

- Requires input validation and restricted tool interfaces.
- Prompt-based safeguards do not guarantee immunity
  to malicious external content.
- Markdown escaping does not replace frontend sanitisation.
- Public deployment requires additional access controls
  and usage limits.

Unique thread identifiers alone do not provide
authentication or authorisation.


## ADR-015: Testing and Evaluation

Status: Accepted

### Decision

Combine deterministic unit tests, graph integration tests
and LLM output evaluations.

Use controlled test fixtures for repeatable testing and
separate live API runs for end-to-end verification.

### Rationale

Conventional tests can validate calculations and state
transitions but cannot fully measure LLM output quality.

Evaluation should cover extraction accuracy, evidence
grounding, structured output and failure recovery.

### Implementation

Test independent analysis and reporting components
without consuming external API quota.

Use mocked model responses for large-dataset processing
and deterministic aggregation tests.

Use reduced API budgets for live integration tests.

Record observed results and known limitations in
docs/evaluation.md.

Separate synthetic test reports from actual
submission sample reports.

### Trade-offs

- Live API tests are affected by changing market data.
- Model outputs may vary between executions.
- Mocked model tests do not validate semantic extraction accuracy.
- Evaluation datasets require maintenance.

The two required live submission samples have been generated
and verified. Across both samples, 112 postings were collected,
87 were relevant and all 87 were successfully analysed.

Twenty-seven distinct offline test suites passed across the
reliability and targeted regression runs. Not all suites were
rerun after the final intake and search selection patch.
The 225-posting test used synthetic data and mocked extraction.
No labelled semantic accuracy benchmark has been completed.


## ADR-016: Jobs API Budget Management

Status: Accepted

### Context

The JSearch Basic plan used during development provides
200 requests per month with a hard quota limit and
an hourly rate limit of 1,000.

Repeated development tests, pagination and search expansion
can consume the available quota unnecessarily.

### Decision

- Limit jobs API calls to 10 per agent run by default.
- Request one page per API call.
- Track attempted API requests across pagination and expansion.
- Use a preferred raw collection target of 100 postings.
- Use a minimum relevant posting threshold of 30.
- Continue analysis with partial evidence when collection
  limits are reached.

### Implementation

The total request budget is shared across the initial
search and up to two expansion rounds.

| Round | Default Cumulative API Budget |
| --- | ---: |
| Initial search | 4 |
| First expansion | 7 |
| Second expansion | 10 |

Collection and expansion terminate when sufficient relevant
evidence is available, search limits are reached or a
blocking API error prevents further retrieval.

Reaching the preferred raw posting target does not
guarantee sufficient relevant evidence.

Search expansions may therefore continue beyond the
raw collection target within the shared request budget.

### Validation

Reduced three-request budgets were validated during
integrated acquisition and final report testing.

Three production CLI runs completed using 4, 7 and
7 API requests respectively.

All remained within the configured ten-request limit.

Conditional rate-limit termination routing has
also been validated.

### Rationale

A bounded request budget improves execution predictability,
reduces unnecessary API usage and preserves capacity for
sample runs, demonstrations and live interviews.

### Trade-offs

- The target of 100 postings may not always be achievable.
- Niche roles may produce limited evidence.
- Search expansion competes with pagination for the same budget.

### Remaining Work

Transient API retry and revised fetch-loop regression tests
have passed. Retryable failures use bounded exponential backoff
within the existing request budget; authentication and rate-limit
responses stop further collection. Persistent monthly quota
tracking remains unimplemented.


## ADR-017: Checkpoint Deserialisation Security

Status: Accepted

### Decision

Configure JsonPlusSerializer with an explicit allowlist
of trusted application schema classes.

Enable strict checkpoint deserialisation during testing.

### Rationale

The graph stores custom Pydantic objects in its
checkpointed state.

Explicit registration supports stricter deserialisation
policies and avoids unrestricted type restoration.

### Implementation

Register the application schemas used by checkpointed
graph state, including acquisition, extraction,
analysis and reporting models.

### Validation

Core graph, integrated acquisition and final report
tests passed with LANGGRAPH_STRICT_MSGPACK=true.

The final integration test explicitly restored the
MarketReport from checkpointed state and verified
equality with the generated report.

### Trade-offs

- New checkpointed schema classes must be registered.
- Strict deserialisation does not provide user authentication.
- In-memory checkpoints remain non-persistent.


## ADR-018: Skill Normalisation and Aggregation

Status: Accepted

### Decision

Use LLM extraction followed by deterministic skill
normalisation and frequency calculation.

Maintain an explicit alias mapping for commonly
encountered skill names.

Count each canonical skill at most once per posting and
assign a consistent category across the report.

Calculate skill percentages using successfully
analysed postings as the denominator and report
extraction coverage separately.

Retain posting identifiers as supporting evidence.

### Rationale

This prevents repeated mentions and naming variations
from artificially inflating skill frequencies.

Deterministic aggregation makes the resulting
statistics reproducible and independently verifiable.

### Implementation

Use case-insensitive canonical skill matching and
explicit aliases for known naming variations.

Keep technical and non-technical skill distributions separate.
Known categories take precedence; otherwise category is resolved
by the majority of unique posting observations, with a
deterministic technical-category tie break. Evidence identifiers
are merged before counting.

Preserve distinct technologies rather than merging
skills solely because their names are similar.

### Validation

All nine skill analysis tests passed, covering:

- Alias normalisation.
- Per-posting deduplication.
- Canonical aggregation.
- Evidence traceability.
- Non-technical skills.
- Partial extraction coverage.
- Invalid and duplicate extraction identifiers.
- Empty datasets.
- Distinct technology preservation.

Large-dataset testing confirmed consistent skill aggregation
across different batch sizes. Fourteen additional normalisation
checks passed, including cross-category consistency. Both final
reports passed the mutually exclusive skill category check.

### Trade-offs

- The alias dictionary requires maintenance.
- Unknown aliases may remain separate.
- Skill categorisation and extraction accuracy depend
  on the language model.
- Deterministic category resolution prevents duplicate category
  counts but does not guarantee semantic category accuracy.
- Partial extraction may introduce sampling bias.

Skill frequency does not establish whether a skill
is mandatory or whether qualified candidates are available.


## ADR-019: Compensation Normalisation

Status: Superseded

This duplicate decision has been consolidated into ADR-010.

ADR-010 is the authoritative compensation normalisation
decision.


## ADR-020: Bounded Recovery and Relevance Caching

Status: Accepted

### Decision

Recover valid structured responses without restarting the entire
workflow. Cache resolved relevance decisions by posting ID.

### Implementation

- Validate returned identifiers and retry only unresolved records.
- Preserve valid extraction results if recovery is exhausted.
- Record unresolved relevance and extraction coverage.
- Use bounded exponential backoff for transient jobs API failures.
- Count attempted HTTP requests against the shared API budget.
- Reject malformed provider payloads and skip invalid records.
- Revalidate vague clarification responses and normalise duplicated
  seniority prefixes in role names.

### Validation

Controlled recovery, relevance cache, retry, provider response,
intake and limited-evidence tests passed. Both final live samples
achieved complete extraction coverage. The final ambiguous sample
also demonstrated approved-query fallback and transient model
failure recovery.

### Trade-offs

Recovery does not guarantee provider availability. Model retries
can increase request pressure; centralised model pacing is not
implemented. Unresolved relevance records may reduce coverage.
An initial search planning failure can still terminate a run.


## ADR-021: Application Session Management

Status: Accepted

### Decision

Expose the existing graph through a FastAPI service without
replicating orchestration or market analysis in the frontend.
Use a single-process in-memory session registry and per-thread
locks for local execution.

### Rationale

This keeps CLI and web execution consistent and supports native
clarification while avoiding premature database infrastructure.

### Implementation and Validation

The API supports run creation, same-thread clarification resumption,
status retrieval, report access and JSON/Markdown downloads. It
validates input, rejects conflicting resume requests and returns
safe error responses. Controlled API and clarification-session
regression tests passed. Frontend lint, type checking and production
build passed.

### Trade-offs

Sessions do not survive process restarts or share state across
workers. Authentication, session expiration, persistent storage
and public deployment controls are not implemented. The application
is intended for local assessment use.


## Open Decisions

### Reliability

- Final batch size and token budget calibration.
- Centralised LLM rate limiting and retry backoff.
- Model fallback and initial search planning recovery.
- Stronger contextual salary provenance and source verification.
- Labelled semantic extraction and relevance evaluations.
- Persistent monthly jobs API quota tracking.
- Parallel batch execution and search plan approval.

### Application Interface

- Persistent checkpoint storage and session expiration.
- Authentication and usage controls for public deployment.
- Deployment platform and multi-worker execution.

These improvements are deferred beyond the current assessment
implementation. The existing application remains runnable locally.
