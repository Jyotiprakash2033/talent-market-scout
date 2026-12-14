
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
- [x] Test clarification limit and graceful termination

### Phase 3 - Data Acquisition
- [x] Generate search plans
- [x] Implement JSearch API client
- [x] Validate cursor-based pagination
- [x] Implement jobs API as a LangChain tool
- [x] Enable model-driven tool calling
- [x] Handle automatic pagination and duplicate postings
- [x] Filter irrelevant postings
- [x] Enforce API request budget
- [x] Broaden insufficient searches (maximum two retries)
- [x] Handle API errors and rate limits

### Phase 4 - Market Analysis
- [ ] Extract relevant information using an LLM
- [ ] Implement batch processing
- [ ] Analyse demand and hiring employers
- [ ] Normalise compensation data
- [ ] Calculate salary statistics
- [ ] Extract and normalise skills
- [ ] Define evidence-based confidence levels

### Phase 5 - Report Generation
- [ ] Define Pydantic output schemas
- [ ] Generate market summaries and insights
- [ ] Generate hiring recommendations
- [ ] Estimate hiring outlook
- [ ] Record assumptions and limitations
- [ ] Export reports as JSON and Markdown

### Phase 6 - Application Interface
- [ ] Expose agent through backend endpoints
- [ ] Build hiring request interface
- [ ] Support clarification and resume workflow
- [ ] Display market insights and evidence
- [ ] Enable report downloads

### Phase 7 - Testing and Evaluation
- [ ] Test clear and ambiguous requests
- [ ] Test insufficient and empty search results
- [ ] Test missing and inconsistent salary data
- [ ] Test processing of more than 200 postings
- [ ] Test API failures and malformed model output
- [ ] Validate report statistics against source data
- [ ] Check for unsupported claims

### Phase 8 - Delivery
- [ ] Complete README and setup instructions
- [ ] Record two real sample runs
- [ ] Document known limitations
- [ ] Complete architecture write-up
- [ ] Record demo walkthrough
- [ ] Deploy application if feasible

## Optional Improvements

To be considered after the core workflow is stable.

- Search plan approval before data collection
- Parallel batch processing using LangGraph Send API
- Model fallback and structured output retries
- Token usage and cost tracking
- Persistent user preferences

## Three-Day Schedule

| Day | Focus                                                         |
| --- | ------------------------------------------------------------- |
| 1   | Planning, setup, core graph and data acquisition              |
| 2   | Market analysis, report generation and application interface  |
| 3   | Testing, evaluation, documentation and delivery               |

## Development Principles

- Prioritise a working end-to-end workflow.
- Keep the agent's decisions traceable.
- Use deterministic calculations where possible.
- Do not generate unsupported market statistics.
- Treat external job descriptions as untrusted data.
- Keep API credentials out of version control.
- Document limitations and trade-offs as they are discovered.
- Add optional features only when the core workflow is reliable.
