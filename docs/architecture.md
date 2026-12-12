
# System Architecture

Status: Proposed

## 1. Design Overview

The Talent Market Scout Agent is designed as a stateful workflow
rather than an open-ended conversational agent.

LangGraph manages execution, conditional routing, human intervention
and state transitions. Language models handle interpretation,
search planning and information extraction, while deterministic
Python functions handle statistical calculations and validation.

The system separates the application interface, agent orchestration,
external data collection and market analysis.

## 2. High-Level Architecture

```mermaid
flowchart TD
    User[Customer Success Manager]
    UI[Next.js Frontend]
    API[FastAPI Backend]
    Graph[LangGraph Agent]
    LLM[Language Model]
    Jobs[Jobs API]
    CP[Checkpointer]
    Report[Market Brief]

    User <--> UI
    UI <--> API
    API <--> Graph
    Graph <--> LLM
    Graph <--> Jobs
    Graph <--> CP
    Graph --> Report
    Report --> API
```

The frontend and backend are kept separate from the core agent
so the workflow can also be executed and tested independently.

## 3. Agent Workflow

```mermaid
flowchart TD
    Start([Start]) --> Intake[Validate Request]
    Intake --> Clear{Request Clear?}

    Clear -->|No| Clarify[Ask User and Pause]
    Clarify -->|Resume| Intake
    Clear -->|Yes| Plan[Generate Search Plan]

    Plan --> Fetch[Fetch Job Postings]
    Fetch --> Filter[Filter and Deduplicate]
    Filter --> Enough{Enough Relevant Postings?}

    Enough -->|No, retries available| Broaden[Broaden Search]
    Broaden --> Fetch
    Enough -->|Yes or retries exhausted| Batch[Prepare Batches]

    Batch --> Extract[LLM Information Extraction]
    Extract --> Aggregate[Aggregate and Calculate Statistics]
    Aggregate --> Brief[Generate Market Brief]
    Brief --> Export[Export JSON and Markdown]
    Export --> End([End])
```

The graph has two primary conditional routing decisions:

1. Whether the hiring request requires clarification.
2. Whether the collected postings are sufficient for analysis.

Search expansion is limited to two additional attempts after
the initial search.

## 4. Component Responsibilities

| Component | Responsibility |
| --- | --- |
| Intake | Interpret and validate hiring requirements |
| Clarification | Ask targeted questions and pause execution |
| Search planner | Generate title variants and search parameters |
| Data collection | Retrieve postings through model-driven tool calls |
| Filtering | Remove irrelevant and duplicate postings |
| Search expansion | Adjust search parameters when evidence is insufficient |
| Batch preparation | Divide postings into manageable groups |
| Extraction | Extract relevant information using the LLM |
| Aggregation | Calculate and merge market statistics |
| Report generation | Produce a validated market brief |
| Export | Convert the brief into JSON and Markdown |

Each component should have a clearly defined responsibility
and should be independently testable where practical.

## 5. Graph State

A typed state schema acts as the shared source of information
throughout the workflow.

The following fields are proposed for the initial implementation.

| Field | Type | Purpose |
| --- | --- | --- |
| request | HiringRequest | Original and clarified hiring requirements |
| needs_clarification | bool | Whether additional input is required |
| questions | list[str] | Current clarification questions |
| clarification_history | list | Questions and user responses |
| search_plan | SearchPlan | Current search parameters |
| search_history | list | Previous searches and their results |
| postings | list[JobPosting] | Collected and deduplicated postings |
| search_retry_count | int | Number of search expansion attempts |
| batches | list | Groups of postings for analysis |
| batch_results | list[BatchResult] | Extracted information from each batch |
| market_statistics | MarketStatistics | Aggregated market measurements |
| market_brief | MarketBrief | Validated final report |
| warnings | list[str] | Data quality issues and limitations |
| errors | list | Recoverable execution failures |
| assumptions | list[str] | Assumptions made during execution |

The final field definitions and types will be refined during
implementation.

## 6. Human-in-the-Loop

When the intake node identifies an ambiguous request, execution
is routed to the clarification node.

The clarification node uses LangGraph's interrupt mechanism to
return questions to the application without completing the run.

A checkpointer preserves the graph state.

The application submits the user's answers using Command(resume=...)
with the same thread identifier.

The updated request is validated again before execution continues.

```mermaid
sequenceDiagram
    participant User
    participant App
    participant Agent
    participant Checkpointer

    User->>App: Submit hiring request
    App->>Agent: Start run with thread ID
    Agent->>Checkpointer: Persist graph state
    Agent-->>App: Interrupt with questions
    App-->>User: Display clarification questions
    User->>App: Submit answers
    App->>Agent: Resume using same thread ID
    Agent->>Checkpointer: Restore state
    Agent->>Agent: Validate updated request
    Agent-->>App: Continue execution
```

Repeated clarification attempts will be bounded to prevent
unnecessary loops. If critical information remains missing,
the system should request a revised hiring request rather than
silently inventing essential details.

## 7. Data Collection

The jobs API will be exposed as a LangChain tool and bound to
the language model.

The model decides which search parameters to use within the
constraints of the current search plan.

The application controls:

- Allowed tool arguments
- Request timeouts
- Pagination limits
- Retry limits
- Deduplication
- API error handling

Raw API responses are converted into a consistent JobPosting
schema before further processing.

Each posting should retain its source identifier and available
source URL for evidence traceability.

## 8. Search Expansion

When the number of relevant postings is below the configured
minimum, the agent may broaden the search by:

- Including additional job title variants
- Expanding the posting date range
- Adjusting geographical scope when appropriate

Search expansion must not silently change the user's essential
hiring requirements.

Any change in geographical scope or search criteria must be
recorded and disclosed in the final report.

A maximum of two expansion attempts is permitted.

## 9. Market Analysis

The analysis pipeline separates information extraction from
statistical calculations.

### LLM Responsibilities

- Assess posting relevance
- Extract requested skills
- Interpret unstructured compensation information
- Identify contextual requirements
- Generate qualitative market insights

### Deterministic Responsibilities

- Count unique relevant postings
- Calculate employer frequencies
- Calculate posting recency
- Normalise and aggregate skill frequencies
- Calculate salary disclosure rates
- Calculate salary median and quartiles

This separation reduces hallucinated statistics and makes
numerical findings reproducible.

## 10. Batch Processing

Large posting collections are divided into smaller batches
before being passed to the language model.

Batch size depends on posting length and the selected model's
context window.

Each batch returns structured extraction results associated
with individual posting identifiers.

The aggregation component combines these results to calculate
market-wide statistics.

Salary medians and quartiles must be calculated from the combined
valid salary observations, not by averaging individual batch
medians or quartiles.

Parallel processing may be introduced after sequential
batch processing is stable.

## 11. Structured Output

Pydantic models define the structure of:

- HiringRequest
- SearchPlan
- JobPosting
- BatchResult
- MarketStatistics
- Insight
- Recommendation
- HiringOutlook
- MarketBrief

The final brief contains:

- Market summary
- Evidence-backed insights
- Confidence levels
- Hiring recommendations
- Hiring outlook
- Run notes and limitations

JSON is the canonical report representation.

Markdown is generated from the validated JSON representation
to ensure that both formats contain consistent information.

## 12. Application Interface

The proposed application consists of a Next.js frontend
and a FastAPI backend.

Initial API endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | /api/runs | Start a new agent execution |
| POST | /api/runs/{id}/resume | Submit clarification answers |
| GET | /api/runs/{id} | Retrieve execution status |
| GET | /api/runs/{id}/report | Retrieve the completed report |

The frontend should support three primary states:

- Processing
- Awaiting user input
- Completed or failed

The core agent must remain executable without the frontend.

## 13. Failure Handling

| Failure | Expected Behaviour |
| --- | --- |
| API timeout | Retry within a bounded limit |
| Rate limit | Respect retry delay and request limits |
| Empty results | Attempt search expansion |
| Insufficient postings | Generate a limited-evidence brief |
| Missing salary data | Report compensation as unavailable |
| Malformed LLM output | Validate and retry within a limit |
| Vague user response | Revalidate and request clarification |
| Large posting collection | Process in batches |
| Unrecoverable failure | Return a meaningful error message |

Partial results must be clearly identified as incomplete.

## 14. Security Considerations

- Keep API credentials on the backend.
- Load secrets from environment variables.
- Validate user inputs and tool arguments.
- Treat external job descriptions as untrusted data.
- Do not execute instructions embedded in retrieved postings.
- Avoid exposing credentials or unnecessary personal data in logs.
- Isolate execution state using unique thread identifiers.

A public deployment must additionally protect against
unauthorised run access and excessive API usage.

## 15. Known Design Limitations

- Jobs API coverage may not represent the entire market.
- Duplicate detection may not identify every syndicated posting.
- Salary statistics may be affected by disclosure bias.
- LLM-based extraction may misclassify skills or relevance.
- Search expansion may introduce less relevant postings.
- Job postings describe employer demand, not candidate supply.
- Hiring outlook is a directional estimate.
- In-memory checkpointing does not survive application restarts.

## 16. Future Improvements

- Persistent checkpoint storage
- Search plan approval
- Parallel batch execution using LangGraph Send
- User preference storage
- Model fallback
- Token usage and cost monitoring
- Additional jobs data providers
- Automated evaluation and regression testing
```
