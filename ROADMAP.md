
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
- [ ] Expose agent through backend endpoints
- [ ] Build hiring request interface
- [ ] Support clarification and resume workflow
- [ ] Display market insights and evidence
- [ ] Enable report downloads
- [ ] Validate frontend and backend integration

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

#### Remaining Reliability Improvements
- [ ] Test missing information and repeated vague responses
- [ ] Test clarification limit and graceful termination
- [ ] Test insufficient and empty search results end to end
- [ ] Add pagination and collection termination regression tests
- [ ] Prevent repeated relevance classification of existing postings
- [ ] Add bounded recovery for incomplete model responses
- [ ] Strengthen numerical salary evidence verification
- [ ] Improve skill alias coverage
- [ ] Test API timeouts, failures and rate limits
- [ ] Test malformed structured model output
- [ ] Test misleading instructions in job descriptions
- [ ] Test independent execution state isolation
- [ ] Evaluate extraction accuracy using labelled fixtures
- [ ] Validate report statistics against source evidence
- [ ] Check final reports for unsupported claims
- [ ] Run final application regression tests

### Phase 8 - Delivery
- [ ] Complete README and setup instructions
- [ ] Verify dependency and environment configuration
- [ ] Record fresh clear-request sample run
- [ ] Record fresh ambiguous-request sample run
- [ ] Review both sample reports and clarification history
- [ ] Document known limitations
- [ ] Complete one-page architecture and technical write-up
- [ ] Record two-to-three-minute demo walkthrough
- [ ] Verify public repository accessibility
- [ ] Check repository for secrets and confidential documents
- [ ] Deploy application if feasible (optional)
- [ ] Complete final submission review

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
- README.md - Setup, usage and project overview
