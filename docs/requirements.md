
# Project Requirements

## 1. Problem Statement

Customer success teams need to understand the talent market before
launching recruitment campaigns. Manually researching job demand,
compensation and required skills is time-consuming and often lacks
consistent supporting evidence.

The Talent Market Scout Agent aims to automate this research and
produce a structured, evidence-backed market brief.

## 2. Target Users

- Customer success managers
- Recruitment and staffing teams
- Hiring managers

## 3. Functional Requirements

### FR-01: Hiring Request

- Accept a job role and geographical location.
- Support optional details such as seniority, work mode and currency.
- Identify missing or ambiguous information.

### FR-02: Human-in-the-Loop Clarification

- Ask 1-3 targeted questions when a request is ambiguous.
- Pause execution until the user responds.
- Resume the same execution with the updated information.
- Skip clarification when the request is sufficiently clear.
- Handle incomplete or vague clarification responses.

### FR-03: Search Planning

Generate a search plan containing:

- Job title and relevant title variants
- Geographical scope
- Posting date range
- Target number of postings

### FR-04: Job Data Collection

- Retrieve real job postings through a public jobs API.
- Allow the language model to invoke the API through tool calling.
- Filter irrelevant postings and remove duplicates.
- Broaden insufficient searches, with a maximum of two retries.
- Continue with available data when the retry limit is reached.

### FR-05: Market Analysis

Analyse collected postings across three dimensions.

#### Demand

- Number of relevant postings
- Posting recency
- Top hiring employers

#### Compensation

- Median salary
- Middle 50% salary range
- Percentage of postings disclosing compensation
- Normalisation to a consistent currency and pay period

#### Skills

- Most frequently requested skills
- Normalisation of skill names and aliases
- Count each skill at most once per posting

Support batch processing when analysing more than 200 postings.

### FR-06: Market Brief

Generate a structured report containing:

- A concise market summary
- Insights with supporting posting counts
- Confidence levels: High, Medium or Low
- Recommended job title, salary band and skills
- Hiring outlook: Favourable, Competitive or Hard to fill
- A reason supporting the hiring outlook
- Clarification history, assumptions and limitations

Provide the report in both JSON and Markdown formats.

## 4. Non-Functional Requirements

### NFR-01: Reliability

- Handle API timeouts, rate limits and failures.
- Handle missing or inconsistent salary information.
- Handle empty and insufficient search results.
- Avoid unbounded retry loops.

### NFR-02: Accuracy

- Base market insights on retrieved job postings.
- Avoid fabricated statistics and unsupported claims.
- Clearly communicate insufficient evidence.
- Maintain traceability between insights and source data.

### NFR-03: Maintainability

- Use modular components with clear responsibilities.
- Maintain typed state and validated output schemas.
- Keep prompts separate from business logic where practical.
- Provide reproducible setup instructions.

### NFR-04: Security

- Store API credentials in environment variables.
- Never commit secrets to the repository.
- Treat external job descriptions as untrusted input.
- Avoid unnecessary collection of personal information.

### NFR-05: Performance

- Manage context window limitations through batching.
- Limit unnecessary API and LLM calls.
- Use bounded search expansion.

### NFR-06: Usability

- Provide a straightforward hiring request interface.
- Clearly communicate clarification requests.
- Present market findings in a readable format.
- Allow users to export the generated report.

## 5. Technical Constraints

- LangGraph StateGraph with a typed state schema.
- LangChain tools bound to a language model.
- Native LangGraph interrupt and resume mechanism.
- Checkpointing for paused execution.
- Conditional edges for clarification and search expansion.
- Pydantic models for structured output.
- Real job data from a permitted public API.
- No off-the-shelf labour market product as the core solution.

## 6. Scope

### Core Scope

- Hiring request validation
- Human-in-the-loop interaction
- Job search and data collection
- Market analysis
- Structured report generation
- Error handling and testing

### Planned Enhancements

- Web-based user interface
- Live deployment
- Search plan approval
- Parallel batch analysis
- Structured output recovery
- Token and cost tracking

### Out of Scope

- Candidate sourcing and screening
- Resume ranking
- Automated job advertisement publishing
- Applicant tracking system integration
- Direct measurement of candidate availability

## 7. Assumptions and Limitations

- Retrieved postings represent a sample of the market,
  not necessarily all available vacancies.
- Salary disclosure varies across employers and locations.
- Job postings measure employer demand, not candidate supply.
- Hiring difficulty is an estimate based on available evidence.
- Data coverage depends on the selected jobs API.
- External API availability and usage limits may affect results.

## 8. Acceptance Criteria

The core system is considered complete when:

- A clear request completes without unnecessary clarification.
- An ambiguous request pauses and resumes correctly.
- Real job postings are retrieved through model-driven tool calls.
- Duplicate postings are excluded from market calculations.
- Insufficient results trigger bounded search expansion.
- Large datasets are processed in batches.
- Salary statistics are reproducible from collected data.
- Reports conform to the defined output schema.
- Every insight includes a confidence level and evidence count.
- Common failure scenarios are handled without crashing.
- JSON and Markdown reports are generated successfully.
