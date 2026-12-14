# Talent Market Scout Agent — Technical Write-up

## 1. Architecture and State Design

I implemented the agent as an explicit LangGraph StateGraph rather than an unrestricted autonomous agent. The workflow separates intake, clarification, search planning, data acquisition, relevance filtering, search expansion, extraction, analysis and reporting into individual nodes.

This structure makes execution predictable, simplifies component testing and allows clarification and search expansion decisions to be controlled through conditional edges.

The typed graph state stores hiring requirements, clarification history, search plans, collected postings, pagination cursors, relevance decisions, extracted observations, execution budgets and the final report. This preserves context across nodes without repeatedly reconstructing information.

Gemini handles semantic interpretation, model-driven tool calling and structured extraction, while deterministic Python functions calculate market statistics, confidence levels and recommendations. This separation reduces unsupported numerical claims. Pydantic validates the final report before JSON and Markdown export.

A FastAPI backend and Next.js frontend expose the same core workflow without duplicating its business logic.

## 2. Human-in-the-Loop

The intake node determines whether the hiring request contains sufficient information. Ambiguous requests are routed to the clarification node, which uses LangGraph's native `interrupt()` mechanism.

MemorySaver preserves the execution state, and the user's response is submitted through `Command(resume=...)` using the same thread identifier. The intake node then revalidates the updated requirements before acquisition begins.

Clarification is limited to three rounds to prevent uncontrolled loops. Questions and answers remain available in the final report. Independent execution threads and session locks prevent state mixing and concurrent resume conflicts within the local backend.

## 3. Failure Modes and Evaluation

During live testing, Gemini occasionally returned incomplete structured responses, invalid search selections and HTTP 429/503 errors. I introduced bounded recovery, selective retries, relevance caching and approved-query fallbacks to preserve usable evidence and prevent invalid tool execution.

Salary extraction also produced inconsistent or unsupported values. Numerical evidence validation rejects observations that cannot be reconciled with their quoted source text.

All 27 offline regression suites passed in the final regression run. A controlled test with 225 synthetic postings produced identical analytical results across batch sizes of 20 and 50.

| Metric | Clear request | Ambiguous request |
|---|---:|---:|
| Collected postings | 57 | 55 |
| Relevant postings | 37 | 50 |
| Extraction coverage | 100% | 100% |
| Clarification rounds | 0 | 1 |
| Jobs API calls | 7 | 7 |
| Salary disclosure | 8.11% | 4.00% |

Both live reports passed schema, evidence consistency, export and execution-budget validation.

However, extraction coverage does not establish semantic accuracy. Salary disclosure remains limited, and seniority variation and employer concentration affect compensation comparability. The agent consequently withholds unsupported numerical salary recommendations. Hiring outlook is directional because job postings measure employer demand rather than candidate availability.

## 4. What's Next

With additional development time, I would prioritise:

- Centralised LLM rate limiting and retry backoff to reduce provider failures.
- A labelled evaluation dataset to measure relevance and extraction precision and recall.
- Stronger seniority matching and salary provenance tracking.
- Persistent checkpoint storage for resumable sessions across application restarts.
- Parallel batch processing using LangGraph Send, subject to provider rate limits.

These improvements would strengthen reliability, analytical accuracy and deployment readiness without changing the core graph architecture.