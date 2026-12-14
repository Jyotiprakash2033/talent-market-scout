# Project Requirements

Status: Core agent and web application implemented.
Representative reliability tests and both live sample runs completed.
Final repository audit and submission deliverables remain in progress.

## 1. Problem Statement

Customer success teams need to understand the talent market
before launching recruitment campaigns.

Manually researching job demand, compensation and required
skills is time-consuming and often lacks consistent
supporting evidence.

The Talent Market Scout Agent aims to automate this research
and produce a structured, evidence-backed market brief that
supports recruitment planning and client communication.


## 2. Target Users

Primary users:

- Customer success managers
- Recruitment and staffing teams

Secondary users:

- Hiring managers
- Recruitment campaign planners


## 3. Functional Requirements

### FR-01: Hiring Request

- Accept a natural-language hiring request.
- Identify the requested job role and geographical location.
- Support optional details such as seniority, work mode,
  currency and additional hiring constraints.
- Identify missing or ambiguous essential information.
- Store interpreted requirements in typed graph state.
- Preserve the original user request.


### FR-02: Human-in-the-Loop Clarification

- Ask one to three targeted questions when a request
  is ambiguous.
- Pause execution using LangGraph's native interrupt mechanism.
- Preserve execution state using a checkpointer.
- Resume the same execution thread with the user's answers.
- Revalidate the updated hiring requirements.
- Skip clarification when the request is sufficiently clear.
- Handle incomplete or vague clarification responses.
- Bound repeated clarification attempts.
- Preserve questions and answers for the final report.

Essential hiring requirements must not be silently invented.


### FR-03: Search Planning

Generate a structured search plan containing:

- Primary job title.
- Relevant job title variants.
- Geographical scope.
- Posting date range.
- Target number of postings.

Search parameters must remain consistent with the
interpreted hiring requirements.

Any assumptions affecting the search should be recorded.


### FR-04: Job Data Collection

- Retrieve real job postings through a permitted public jobs API.
- Expose the jobs API as a LangChain tool bound to the model.
- Allow the model to select search arguments.
- Validate tool arguments before API execution.
- Normalise provider responses into a consistent posting schema.
- Retain available source identifiers and source URLs.
- Support pagination where available.
- Remove duplicate postings.
- Filter postings against the requested role and location.
- Respect explicit seniority and work-mode requirements.
- Broaden insufficient searches with a maximum of two
  additional search attempts.
- Continue with available evidence when search limits
  are reached.
- Disclose insufficient evidence in the final report.

Collection targets are preferred evidence targets,
not guaranteed retrieval counts.

Automatic search expansion must not silently change
essential hiring requirements.


### FR-05: Market Analysis

Use a language model to interpret retrieved job postings
and extract relevant market information.

Use deterministic calculations where numerical
reproducibility is required.

Analyse collected postings across three dimensions.

#### Demand

- Number of relevant postings.
- Posting recency.
- Number of identifiable hiring employers.
- Top hiring employers.
- Common observed job titles.
- Available employer and posting date coverage.

Posting counts must represent the collected sample rather
than unsupported estimates of the entire labour market.

#### Compensation

- Median comparable salary.
- Middle 50% salary range.
- Percentage of postings disclosing compensation.
- Number of comparable salary observations.
- Normalisation to a consistent pay period.
- Comparison within a consistent currency.
- Distinction between employer-disclosed and estimated
  compensation.
- Exclusion of invalid or non-comparable observations.

Where multiple currencies are present, the implementation
may analyse them separately rather than introduce
unsupported currency conversions.

Missing compensation must not be replaced with invented
salary observations.

Insufficient evidence must be disclosed.

#### Skills

- Most frequently requested skills.
- Technical and non-technical skill requirements.
- Normalisation of skill names and spelling variants.
- Per-posting skill deduplication.
- Supporting posting counts.
- Skill frequencies and extraction coverage.

Repeated mentions of the same canonical skill must not
artificially increase its frequency.

#### Batch Processing

Support batch processing when analysing collections
containing more than 200 postings.

Merge structured per-posting observations across batches.

Calculate global statistics from the combined evidence,
rather than averaging batch-level medians or percentages.


### FR-06: Market Brief

Generate a validated structured market report containing
the following sections.

#### Brief Summary

- Two to three sentences describing the observed market
  for the requested role and location.
- Important findings and major evidence limitations.

#### Market Insights

- Findings covering demand, compensation and skills.
- A confidence level for every insight.
- The number of supporting postings or observations.
- Traceable supporting evidence identifiers.

Supported confidence levels:

- High
- Medium
- Low

Confidence thresholds must be defined, justified and
applied consistently.

#### Hiring Recommendations

Provide practical recommendations covering:

- Suggested job title and positioning.
- Salary band or compensation positioning.
- Skills to prioritise in the job description.

When comparable salary evidence is insufficient,
withhold unsupported numerical recommendations and
explain what additional evidence is required.

#### Hiring Outlook

Return exactly one of the following classifications:

- Favourable
- Competitive
- Hard to fill

Include a concise supporting reason.

Disclose the limitations of estimating hiring difficulty
from job posting data.

#### Run Notes

Preserve:

- Original hiring request.
- Clarification questions and answers.
- Assumptions made during execution.
- Number of postings collected and analysed.
- Search history and expansion attempts.
- Jobs API request counts.
- Warnings, errors and limitations.

#### Output Formats

Provide the market brief in:

- Structured JSON.
- Readable Markdown.

Both formats must represent the same validated report.


## 4. Non-Functional Requirements

### NFR-01: Reliability

- Handle API timeouts, rate limits and failures gracefully.
- Handle missing or inconsistent salary information.
- Handle empty and insufficient search results.
- Handle large posting collections.
- Handle vague requests and clarification responses.
- Detect invalid or incomplete model outputs.
- Avoid unbounded clarification, retrieval and retry loops.
- Preserve usable partial evidence when appropriate.
- Communicate failures and limitations clearly.

Representative recovery and regression testing has been completed.
Comprehensive reliability across all provider failures and inputs
has not been established.


### NFR-02: Accuracy and Evidence Grounding

- Base market findings on retrieved job postings.
- Avoid fabricated statistics and unsupported claims.
- Calculate numerical statistics reproducibly.
- Clearly communicate insufficient evidence.
- Maintain traceability between findings and source data.
- Validate supporting evidence identifiers and counts.
- Disclose salary normalisation assumptions.
- Distinguish extraction coverage from extraction accuracy.
- Avoid presenting directional hiring outlooks as measured
  candidate scarcity or confirmed hiring difficulty.

Structural validation alone is not sufficient to
establish factual accuracy.


### NFR-03: Maintainability

- Use modular components with clear responsibilities.
- Maintain typed graph state and validated schemas.
- Separate provider-specific integrations from analysis.
- Keep prompts separate from business logic where practical.
- Maintain meaningful engineering decision records.
- Provide reproducible setup and execution instructions.
- Support independent component and integration testing.
- Use meaningful version-control commit messages.


### NFR-04: Security

- Store API credentials in environment variables.
- Provide a secret-free environment configuration example.
- Never commit credentials or API keys.
- Treat external job descriptions as untrusted input.
- Validate model-selected tool arguments.
- Restrict unauthorised external tool execution.
- Avoid unnecessary collection of personal information.
- Protect checkpointed execution state.
- Do not commit confidential assessment materials.

Any public deployment must additionally consider
authentication, access controls and API usage limits.


### NFR-05: Performance and Resource Management

- Manage context window limitations through batching.
- Limit unnecessary API and language model calls.
- Use bounded search expansion.
- Apply request timeouts.
- Track jobs API consumption per execution.
- Respect provider quotas and rate limits.
- Use mocked responses for repeatable tests where practical.

Performance optimisation must not compromise
evidence quality or report correctness.


### NFR-06: Usability

- Provide a straightforward hiring request interface.
- Clearly display clarification questions.
- Allow users to resume interrupted execution.
- Present findings in a readable format.
- Explain evidence confidence and limitations.
- Allow users to export generated reports.
- Provide meaningful failure messages.

A command-line interface is sufficient for core execution.

A web interface is implemented using FastAPI and Next.js,
including clarification, report inspection and downloads.


## 5. Technical Constraints

### Mandatory Requirements

- LangGraph StateGraph with a typed state schema.
- Explicit graph nodes and execution transitions.
- Conditional edges for clarification and search expansion.
- Native LangGraph interrupt() mechanism.
- Native Command(resume=...) mechanism.
- Checkpointing that preserves paused execution.
- Same-thread resumption following clarification.
- Jobs API exposed as a LangChain @tool bound to the model.
- Real job data from a permitted public API.
- Pydantic models for structured report output.
- No off-the-shelf labour-market or salary product as
  the core solution.

The structured brief must not depend on parsing
unrestricted free-text model output.

Data collection must comply with the selected
provider's terms of use.

### Selected Implementation Technologies

| Component | Technology |
| --- | --- |
| Core language | Python 3.12 |
| Agent orchestration | LangGraph |
| Model integration | LangChain |
| Language model | Google Gemini |
| Jobs provider | JSearch by OpenWeb Ninja |
| HTTP client | HTTPX |
| Structured validation | Pydantic |
| Configuration | Pydantic Settings |
| Checkpointing | MemorySaver |
| Local interface | CLI |
| Backend | FastAPI |
| Frontend | Next.js, React, TypeScript |
| Report formats | JSON and Markdown |

The selected web application technologies are
FastAPI, Next.js, React and TypeScript.

These web technologies are implementation choices,
not mandatory assessment requirements.


## 6. Scope

### Core Scope

- Hiring request interpretation and validation.
- Human-in-the-loop interaction.
- Stateful interruption and resumption.
- Search planning.
- Model-driven jobs API tool calling.
- Job search, pagination and deduplication.
- Posting relevance assessment.
- Bounded search expansion.
- Batched information extraction.
- Demand, compensation and skill analysis.
- Evidence-based confidence assessment.
- Structured report generation.
- Hiring recommendations and outlook.
- JSON and Markdown exports.
- Graceful error handling.
- Core testing and evaluation.

### Recommended Enhancements

- Minimal web interface supporting clarification — implemented.
- Live application deployment — deferred.
- Search plan approval or editing before retrieval — deferred.
- Parallel batch analysis using LangGraph Send — deferred.
- Bounded structured output recovery — implemented; model fallback deferred.

These enhancements should be prioritised after
establishing a working core implementation.

### Stretch Goal

- Long-term user preference memory using LangGraph Store.

Potential remembered preferences include compensation
currency and other reusable hiring settings.

### Additional Engineering Improvements

- Token and cost tracking.
- Persistent checkpoint storage.
- Broader extraction evaluation datasets.
- Numerical salary evidence verification — implemented for supported formats; broader semantic verification remains open.
- Relevance classification caching — implemented.
- Persistent provider quota tracking — deferred.
- Centralised LLM rate limiting and retry backoff — deferred.

These are project-specific improvements rather than
additional mandatory assessment requirements.

### Out of Scope

- Candidate sourcing and screening.
- Resume ranking.
- Automated job advertisement publishing.
- Applicant tracking system integration.
- Direct measurement of candidate availability.
- Guaranteed predictions of hiring difficulty.
- Comprehensive labour market census.
- Automated recruitment decisions.


## 7. Assumptions and Limitations

- Retrieved postings represent a sample of the market,
  not necessarily all available vacancies.
- Search coverage depends on the selected jobs API.
- Salary disclosure varies across employers and locations.
- Advertised compensation may differ from actual pay.
- Salary annualisation requires working-period assumptions.
- Different currencies are analysed separately unless
  a reliable conversion method is introduced.
- LLM relevance and extraction decisions may contain errors.
- Job postings measure employer demand, not candidate supply.
- Hiring difficulty is a directional assessment based on
  available evidence.
- Confidence thresholds are engineering heuristics rather
  than calibrated statistical confidence intervals.
- External API availability and usage limits may affect results.
- In-memory checkpoints do not survive application restarts.
- The local API uses process-local sessions and has no authentication.
- Salary samples may mix seniority levels and concentrate observations
  within one employer.
- Source URLs and structural evidence checks do not independently verify
  the original salary disclosures or skill extractions.
- Mixed currencies are kept separate rather than converted to one currency.

Known limitations must remain visible in generated
reports and project documentation.


## 8. Acceptance Criteria

### Core Functional Acceptance

The core system is considered functionally complete when:

- A clear request completes without unnecessary clarification.
- An ambiguous request pauses and resumes correctly.
- The graph uses typed state and explicit conditional routing.
- Real job postings are retrieved through model-driven tools.
- Duplicate postings are excluded from market calculations.
- Insufficient results trigger bounded search expansion.
- Search expansion terminates after at most two attempts.
- Large datasets are processed in batches.
- Salary statistics are reproducible from valid observations.
- Skill frequencies use normalised per-posting observations.
- Reports conform to the defined output schema.
- Every insight includes confidence and evidence counts.
- Exactly one hiring outlook is returned with a reason.
- Clarification history and assumptions are preserved.
- Missing evidence is disclosed rather than invented.
- JSON and Markdown reports are generated successfully.

### Reliability Acceptance

Final reliability acceptance additionally requires
validation of representative edge cases:

- Missing or ambiguous hiring information.
- Vague clarification responses.
- Empty and insufficient search results.
- API timeouts, rate limits and errors.
- Invalid or incomplete structured model responses.
- Missing or inconsistent compensation.
- Unknown or inconsistent evidence identifiers.
- Checkpoint interruption and restoration.
- Large-dataset aggregation.

The application must avoid misleading reports and
uncontrolled execution when encountering these conditions.

Current evaluation results are maintained in
docs/evaluation.md.


## 9. Implementation Coverage

Status as of Phase 8 submission preparation (14 December 2026).

| Requirement | Status | Validation |
| --- | --- | --- |
| FR-01: Hiring request | Implemented | Controlled and live tests |
| FR-02: Clarification | Implemented | Native interrupt/resume, session tests and final live ambiguous CLI run |
| FR-03: Search planning | Implemented | Controlled and live tests |
| FR-04: Data collection | Implemented | Live acquisition, pagination, retry and tool-selection tests; semantic relevance remains imperfect |
| FR-05: Demand analysis | Implemented | Controlled and live tests |
| FR-05: Compensation analysis | Implemented | Controlled numerical and salary evidence tests; independent source verification pending |
| FR-05: Skill analysis | Implemented | Controlled and live tests |
| FR-05: Large-dataset batching | Implemented | 225-posting mocked model tests |
| FR-06: Market brief | Implemented | Final report integration tests |
| FR-06: Hiring recommendations | Implemented | Controlled and live tests |
| FR-06: Hiring outlook | Implemented | Controlled classification tests |
| FR-06: JSON and Markdown exports | Implemented | Controlled tests and both final sample consistency checks |
| NFR-01: Reliability | Implemented with limitations | Bounded recovery, API retries, caching and fallback tests; provider outages remain possible |
| NFR-02: Accuracy | Partial | Broader semantic evaluation pending |
| NFR-03: Maintainability | Implemented; final review pending | Modular implementation, regression scripts and engineering documentation |
| NFR-04: Security | Partial | Local safeguards and session locks implemented; final secret audit and public deployment controls pending |
| NFR-05: Performance | Partial | Batching and API budgets validated; latency, token benchmarking and centralised model throttling pending |
| NFR-06: Usability | Implemented | CLI and web dashboard operational; API tests and frontend build passed; live browser clarification not independently verified |

All mandatory framework and graph architecture
requirements have been implemented.

Core functionality has passed end-to-end integration
testing, including final report checkpoint restoration.

This does not establish full reliability or
submission acceptance.

The 27 offline test suites passed across development and targeted
regression runs. This is not a fresh full-suite execution after the
last patch. Both final live samples passed automated report verification.
Together they contain 87 relevant and successfully analysed postings
from 112 collected postings, using 14 jobs API requests.

The following remain pending:

- Broader labelled relevance and extraction evaluation, including
  malicious-input cases and independent source verification.
- Final repository and secret-history audit.
- Final documentation review and public repository push.
- Recording and publishing the demo walkthrough.
- Final submission.


## 10. Submission Deliverables

### D-01: Public GitHub Repository

Required contents:

- Clean and modular source code.
- Meaningful commit history.
- README.md.
- Reproducible setup instructions.
- Execution instructions.
- Known limitations.
- Secret-free .env.example.
- Two real sample runs.

The repository must be public and accessible.

API credentials and confidential assessment materials
must not be included.

Status: Local implementation and samples complete; final documentation,
repository audit, push and public accessibility verification pending.


### D-02: Two Real Sample Runs

Store the final sample reports in samples/.

#### Clear Request

Input: Data Analyst, Bangalore

Expected behaviour:

- Proceed without unnecessary clarification.
- Retrieve real postings.
- Generate a complete market report.

Required files:

- samples/clear_request/report.json
- samples/clear_request/report.md

#### Ambiguous Request

Input: Engineer, Texas

Expected behaviour:

- Identify ambiguity.
- Pause and ask targeted questions.
- Resume with actual user answers.
- Retrieve postings for the clarified request.
- Generate a complete market report.
- Preserve clarification questions and answers.

Required files:

- samples/ambiguous_request/report.json
- samples/ambiguous_request/report.md

Both samples must be generated using real execution
rather than synthetic evaluation fixtures.

Previous development runs are not designated as
final submission samples.

Status: Completed and automatically verified.

The clear sample contains 37 relevant postings from 57 collected;
the ambiguous sample contains 50 relevant postings from 55 collected.
Both achieved 100% extraction coverage, used seven jobs API calls
and one search expansion each. The clear sample predates the last
search-selection patch. Coverage does not establish semantic accuracy.
The ambiguous sample preserved one actual clarification exchange.


### D-03: Technical Write-Up

Prepare a concise one-page technical write-up covering:

- Graph architecture and state design.
- Reasons for the selected architecture.
- Human-in-the-loop interruption and resumption.
- Observed failure modes and limitations.
- Improvements with additional development time.

Accepted formats include Markdown, Google Docs or PDF.

Status: Draft prepared for docs/technical-writeup.md; local file and
final one-page presentation still to be confirmed.


### D-04: Demo Walkthrough

Prepare a two-to-three-minute screen recording covering:

- Agent graph and state.
- Important source code components.
- Key engineering decisions.
- Human-in-the-loop behaviour.
- Known limitations where relevant.

Provide an accessible recording link.

A separate recording showing the agent running
may be included as an optional demonstration.

Status: Recording guide prepared; recording and accessible link pending.


### D-05: Optional Deployment

Provide an accessible live application link if the
application is deployed.

Deployment is recommended but not mandatory.

Status: Deferred; local application is implemented, but no public
deployment has been verified.


## 11. Final Submission Acceptance

The project is submission-ready when:

- Mandatory technical requirements are implemented.
- Core integration and representative reliability tests pass.
- Both required real sample runs are generated and reviewed.
- README and environment setup instructions are reproducible.
- Known limitations are documented honestly.
- The one-page technical write-up is complete.
- The demo walkthrough is complete and accessible.
- The public repository contains no secrets.
- The confidential assessment document is excluded.
- Required submission links are available.

Current status: the mandatory core implementation and both sample
exports are complete. Final submission acceptance is not yet claimed
because repository security, public accessibility, the write-up file
and the demo recording still require confirmation.

The implementation should also be understandable enough
to explain and demonstrate during a live technical interview.

Optional enhancements must not delay completion of
mandatory submission deliverables.

Detailed implementation decisions are maintained in
docs/decisions.md.

Architecture is documented in docs/architecture.md.

Validation results are maintained in docs/evaluation.md.

Development milestones are tracked in ROADMAP.md.
