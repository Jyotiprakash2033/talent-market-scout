# Development Roadmap

## Goal

Build a talent market research agent that helps customer success
teams make informed hiring decisions using real job postings.

The agent should handle unclear hiring requests, gather relevant
market data, analyse demand, compensation and skills, and generate
a structured report with supporting evidence.

## Development Plan

### Phase 0 - Planning
- [x] Define project requirements
- [x] Design the initial architecture
- [x] Document technical decisions
- [x] Establish evaluation criteria

### Phase 1 - Environment Setup
- [x] Set up Python environment
- [x] Install required dependencies
- [x] Configure environment variables
- [x] Validate LLM API access
- [x] Validate jobs API access (JSearch)

### Phase 2 - Core Agent
- [x] Define typed graph state
- [x] Implement LangGraph StateGraph
- [x] Validate hiring requests
- [x] Implement conditional routing
- [x] Add clarification questions
- [x] Implement checkpointing and pause/resume
- [x] Implement interactive CLI
- [x] Validate strict checkpoint deserialisation
- [x] Implement clarification limits and graceful termination

### Phase 3 - Data Acquisition
- [x] Generate search plans
- [x] Implement JSearch API client
- [x] Validate initial cursor-based pagination
- [x] Implement jobs API as a LangChain tool
- [x] Enable model-driven tool calling
- [x] Handle automatic pagination and duplicate postings
- [x] Filter irrelevant postings
- [x] Enforce API request budget
- [x] Broaden insufficient searches (maximum two retries)
- [x] Implement basic API error and rate-limit handling

### Phase 4 - Market Analysis
- [x] Extract relevant information using an LLM
- [x] Implement batch processing
- [x] Analyse demand and hiring employers
- [x] Normalise compensation data
- [x] Calculate salary statistics
- [x] Extract and normalise skills
- [x] Define evidence-based confidence levels

### Phase 5 - Report Generation
- [x] Define Pydantic output schemas
- [x] Generate market summaries and insights
- [x] Generate hiring recommendations
- [x] Estimate hiring outlook
- [x] Record assumptions and limitations
- [x] Export reports as JSON and Markdown

### Phase 6 - Application Interface
- [x] Expose agent through backend endpoints
- [x] Build hiring request interface
- [x] Support clarification and resume workflow
- [x] Display market insights and evidence
- [x] Enable report downloads
- [x] Validate frontend and backend integration

### Phase 7 - Testing and Evaluation

#### Completed Validation
- [x] Test initial clear and ambiguous requests
- [x] Test native interruption and same-thread resumption
- [x] Test bounded search expansion and API budgets
- [x] Test missing and inconsistent salary data
- [x] Test processing of more than 200 postings using mocked responses
- [x] Validate deterministic numerical calculations
- [x] Validate report schemas and evidence consistency
- [x] Test JSON and Markdown export consistency
- [x] Validate live end-to-end core execution
- [x] Validate final report checkpoint restoration

#### Reliability Improvements
- [x] Test missing information and repeated vague responses
- [x] Test clarification limit and graceful termination
- [x] Test insufficient and empty search results end to end
- [x] Add pagination and collection termination regression tests
- [x] Prevent repeated relevance classification of existing postings
- [x] Add bounded recovery for incomplete model responses
- [x] Strengthen numerical salary evidence verification
- [x] Improve skill alias coverage
- [x] Test API timeouts, failures and rate limits
- [x] Test malformed structured model output
- [ ] Test misleading instructions in job descriptions
- [x] Test independent execution state isolation
- [ ] Evaluate extraction accuracy using a broader labelled dataset
- [ ] Independently validate report statistics against source evidence
- [x] Complete semantic review of final reports for unsupported claims
- [x] Implement bounded tool selection recovery and approved-query fallback
- [x] Validate 27 offline regression suites across development and reliability testing
- [x] Validate frontend linting, TypeScript checks and production build
- [x] Run targeted regression tests after final reliability changes
- [x] Run final repository-wide regression checks before delivery

Representative reliability scenarios have been validated.
Remaining evaluation tasks concern broader semantic accuracy,
adversarial inputs and independent source verification.

### Phase 8 - Delivery
- [x] Complete README and setup instructions
- [x] Verify dependency and environment configuration
- [x] Record fresh clear-request sample run
- [x] Record fresh ambiguous-request sample run
- [x] Review both sample reports and clarification history
- [x] Document known limitations
- [x] Prepare one-page architecture and technical write-up
- [x] Prepare demo walkthrough script and recording guide
- [x] Record two-to-three-minute demo walkthrough
- [x] Verify public repository accessibility
- [x] Check repository for secrets and confidential documents
- [ ] Deploy application if feasible (optional)
- [x] Complete final documentation synchronisation
- [x] Commit and push final implementation and sample reports
- [x] Complete final submission review

#### Final Sample Results

| Metric | Clear request | Ambiguous request |
| --- | ---: | ---: |
| Collected postings | 57 | 55 |
| Relevant postings | 37 | 50 |
| Successfully analysed postings | 37 | 50 |
| Extraction coverage | 100% | 100% |
| Clarification rounds | 0 | 1 |
| Jobs API calls | 7 | 7 |
| Search expansions | 1 | 1 |

Both samples passed automated schema validation, evidence
consistency checks, export consistency checks and execution
budget validation.

Extraction coverage does not establish semantic extraction
accuracy. Compensation confidence remains Low in both samples
because of limited comparable salary evidence.

## Optional Improvements

To be considered after the core workflow is stable.

- Search plan approval before data collection
- Parallel batch processing using LangGraph Send API
- Fallback language model
- Token usage and cost tracking
- Persistent checkpoint storage
- Persistent user preferences using LangGraph Store
- Additional jobs data providers
- Persistent API quota tracking
- Centralised LLM rate limiting and retry backoff
- Stronger salary provenance tracking
- Improved seniority matching and compensation comparability
- Authentication and usage controls for public deployment

## Three-Day Schedule

| Day | Focus |
| --- | --- |
| 1 | Planning, setup, core graph and data acquisition |
| 2 | Market analysis, report generation and application interface |
| 3 | Testing, evaluation, documentation and delivery |

The schedule is a development guide rather than a strict
implementation constraint.

Mandatory deliverables take priority over optional enhancements.

## Development Principles

- Prioritise a working end-to-end workflow.
- Keep the agent's decisions traceable.
- Use deterministic calculations where possible.
- Do not generate unsupported market statistics.
- Treat external job descriptions as untrusted data.
- Keep API credentials out of version control.
- Document limitations and trade-offs as they are discovered.
- Distinguish controlled tests from live evaluations.
- Add optional features only when the core workflow is reliable.

## Supporting Documentation

- docs/requirements.md - Project requirements and acceptance criteria
- docs/architecture.md - System design and implementation
- docs/decisions.md - Engineering decisions and trade-offs
- docs/evaluation.md - Test results and known evaluation limitations
- docs/technical-writeup.md - Technical approach and engineering summary
- README.md - Setup, usage and project overview