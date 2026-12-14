
# Engineering Decisions

This document records important technical decisions made during
the development of the Talent Market Scout Agent.

Decisions may change as implementation progresses and new
constraints are discovered.

Status:
- Accepted: Decision finalised.
- Proposed: Requires validation.
- Superseded: Replaced by a later decision.

## ADR-001: Agent Orchestration

Status: Accepted

### Decision
Use LangGraph StateGraph with an explicit typed state.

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


## ADR-002: Programming Language and Frameworks

Status: Accepted

### Decision
Use Python for the core agent and FastAPI for the backend.

Use Next.js, React and TypeScript for the planned frontend.

### Alternatives
- Python with Streamlit
- Full-stack TypeScript
- Command-line interface only

### Rationale
Python provides a mature ecosystem for LLM integration,
data processing and agent orchestration.

FastAPI provides typed request validation and separates the
agent from the application interface.

Next.js provides flexibility for building an interactive
market research interface.

These technologies also align with the target engineering role.

### Trade-offs
- Separate frontend and backend environments.
- Additional integration and deployment effort.
- A simpler interface remains a fallback if time is limited.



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
- Validated job search coverage for India and the United States.
- Availability of job descriptions, employer names,
  posting dates and source URLs.
- Cursor-based pagination.
- Free-tier quota sufficient for controlled development.

### Validation Results

- Bangalore search: HTTP 200, 10 postings.
- Austin search: HTTP 200, 10 postings.
- Pagination test: 10 postings on the first page and
  7 on the second page.
- No overlapping posting IDs in the pagination test.
- Posting normalisation completed successfully.

### Trade-offs

- Free-tier limit of 200 requests per month.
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



## ADR-005: Human-in-the-Loop and Checkpointing

Status: Accepted

### Decision
Use LangGraph interrupt() and Command(resume=...)
with thread-based checkpointing.

Start with an in-memory checkpointer.

### Alternatives
- Restart the entire workflow after clarification
- Manually persist and reconstruct execution state
- Database-backed checkpointing from the beginning

### Rationale
Native interrupts allow execution to pause and resume
without restarting the entire graph.

In-memory checkpointing is sufficient for initial
development and local demonstrations.

### Trade-offs
- In-memory state is lost after application restarts.
- Multiple backend workers cannot safely share local state.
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

### Trade-offs
- Additional model calls may increase latency and cost.
- Generated search arguments may require correction.
- Tool execution must enforce pagination, timeout and retry limits.


## ADR-007: Hybrid Market Analysis

Status: Accepted

### Decision
Use the LLM for semantic extraction and Python functions
for numerical calculations.

### LLM Responsibilities
- Posting relevance assessment
- Skill extraction
- Unstructured information interpretation
- Qualitative market interpretation

### Python Responsibilities
- Deduplication
- Posting and employer counts
- Skill frequency aggregation
- Salary normalisation
- Median and quartile calculations
- Confidence threshold evaluation

### Alternatives
- Perform all analysis using an LLM
- Perform all analysis using rule-based extraction

### Rationale
Language models handle variations in natural language well,
but numerical calculations need to be reproducible.

Separating extraction from aggregation reduces the risk
of hallucinated market statistics.

### Trade-offs
- Requires additional intermediate schemas.
- Extraction errors can still affect downstream statistics.
- Normalisation rules require maintenance.


## ADR-008: Batch Processing

Status: Accepted

### Decision
Process postings in batches using configurable batch sizes.

Initially use sequential execution and merge structured
per-posting extraction results.

### Alternatives
- Process all postings in one model request
- Parallel processing using LangGraph Send
- Process each posting individually

### Rationale
Batching controls context usage and reduces the risk
of truncated model responses.

Sequential processing provides a simpler baseline for
debugging and validating aggregation.

### Trade-offs
- Sequential execution may increase total latency.
- Smaller batches increase the number of model calls.
- Parallel execution requires additional rate-limit handling.

### Important Constraint
Aggregate the underlying observations rather than
averaging batch-level medians, quartiles or percentages.


## ADR-009: Search Expansion Strategy

Status: Accepted

### Decision
Use bounded search expansion when the number of relevant
postings is insufficient.

Allow a maximum of two expansion attempts.

Expand title variants and posting date ranges before
considering changes to geographical scope.

### Alternatives
- Accept the initial search results without expansion
- Continue searching until the target count is reached
- Automatically expand all search parameters

### Rationale
Niche roles and smaller markets may return limited results.

Controlled expansion improves coverage without allowing
unbounded execution or silently changing hiring requirements.

### Trade-offs
- Broader searches may introduce irrelevant postings.
- Additional searches consume API quota.
- Some requests will remain evidence-limited.

The minimum posting threshold will be selected after
testing the data provider.


## ADR-010: Compensation Normalisation

Status: Proposed

### Decision
Normalise valid compensation observations to a consistent
currency and annual pay period.

Represent salary ranges using their midpoint when calculating
the distribution of advertised compensation.

Preserve original salary values and disclose assumptions.

### Alternatives
- Analyse salary minimums and maximums separately
- Analyse each pay period independently
- Use an external salary estimation service

### Rationale
Compensation values must be comparable before aggregation.

Midpoint-based statistics provide a straightforward
representation of advertised salary ranges.

### Trade-offs
- Advertised ranges may not reflect actual compensation.
- Annualising hourly pay requires working-hour assumptions.
- Currency conversion requires a reliable exchange rate.
- Midpoints can hide variation within individual salary ranges.

Missing or ambiguous salaries must not be replaced with
invented values.

Provider-estimated salaries should be distinguished from
employer-disclosed salaries.


## ADR-011: Confidence and Evidence

Status: Proposed

### Decision
Assign confidence levels using deterministic rules based on
sample size, data completeness and evidence quality.

Each insight should include its supporting posting count.

Retain source posting identifiers for traceability.

### Alternatives
- Allow the LLM to assign confidence without constraints
- Use posting count as the only confidence indicator

### Rationale
A large sample does not necessarily provide strong evidence
if the underlying data is incomplete or inconsistent.

Explicit confidence rules make report quality easier
to evaluate and reproduce.

### Trade-offs
- Confidence thresholds require calibration.
- Confidence tags are heuristic rather than statistical
  confidence intervals.
- Evidence quality varies across insight categories.

Final thresholds will be defined during implementation
and evaluation.


## ADR-012: Hiring Outlook

Status: Accepted

### Decision
Generate a directional hiring outlook using available
demand, compensation and employer competition indicators.

Return one of:
- Favourable
- Competitive
- Hard to fill

Include a supporting reason and disclose limitations.

### Alternatives
- Treat posting volume as a direct measure of hiring difficulty
- Use an external labour market scoring product

### Rationale
Job postings provide evidence of employer demand but
do not directly measure available candidate supply.

The outlook should support decision-making without
claiming certainty about actual hiring difficulty.

### Trade-offs
- Cannot reliably estimate time-to-hire.
- Cannot measure candidate scarcity directly.
- Low-evidence markets may produce uncertain estimates.


## ADR-013: Structured Output and Export

Status: Accepted

### Decision
Generate the final market brief using Pydantic schemas.

Treat validated JSON as the canonical report format
and render Markdown from the same data.

### Alternatives
- Generate free-form Markdown directly
- Generate JSON and Markdown independently
- Parse structured fields from free-text model responses

### Rationale
Schema validation ensures consistent report structure.

Rendering both formats from the same validated data
prevents inconsistencies between outputs.

### Trade-offs
- Requires explicit schema definitions.
- Malformed model outputs require recovery handling.
- Structural validity does not guarantee factual accuracy.


## ADR-014: Security and Secret Management

Status: Accepted

### Decision
Store API credentials in environment variables.

Keep external API calls and model credentials on the backend.

Treat retrieved job descriptions as untrusted input.

### Rationale
The application interacts with external services and
processes third-party text.

Retrieved content must not be allowed to override
agent instructions or trigger unauthorised tool calls.

### Trade-offs
- Requires input validation and restricted tool interfaces.
- Public deployment requires additional access controls
  and usage limits.

No API keys or confidential assessment documents
will be committed to the public repository.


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

### Trade-offs
- Live API tests are affected by changing market data.
- Model outputs may vary between executions.
- Evaluation datasets require maintenance.


## ADR-016: Jobs API Budget Management

Status: Accepted

### Context

The JSearch Basic plan provides 200 requests per month
with a hard quota limit and an hourly rate limit of 1,000.

Repeated development tests, pagination and search expansion
can consume the available quota unnecessarily.

### Decision

- Limit jobs API calls to 10 per agent run.
- Initially request one page per API call.
- Track API requests across pagination and search expansion.
- Stop collection when the target or request budget is reached.
- Use saved responses and mock fixtures for repeatable tests.
- Continue analysis with partial data when the budget is exhausted.

### Rationale

A bounded request budget improves execution predictability,
reduces unnecessary API usage and preserves capacity for
sample runs, demonstrations and live interviews.

### Trade-offs

- The target of 100 postings may not always be achievable.
- Niche roles may produce limited evidence.
- Search expansion competes with pagination for the same budget.

### Implementation Status

Configuration limits are defined.
Runtime budget enforcement is pending.



## Open Decisions

- Final LLM provider and model
- Jobs API coverage and request limits
- Minimum relevant posting threshold
- Target posting count
- Batch size and token budget
- Salary conversion and exchange rate policy
- Skill normalisation strategy
- Confidence scoring thresholds
- Hiring outlook scoring methodology
- Deployment platform
- Persistent checkpoint storage

These decisions will be updated after implementation
and empirical validation.
