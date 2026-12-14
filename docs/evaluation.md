
# Testing and Evaluation

Status: In Progress

## 1. Objectives

The evaluation process should verify that the agent:

- Follows the intended graph workflow.
- Pauses and resumes execution correctly.
- Retrieves relevant job postings.
- Produces accurate and reproducible statistics.
- Generates evidence-backed recommendations.
- Handles failures without producing misleading results.

Testing will cover both conventional software behaviour
and language model output quality.

## 2. Testing Strategy

### Unit Tests

Test individual components without external API dependencies.

- Input validation
- Search parameter validation
- Duplicate detection
- Salary normalisation
- Statistical calculations
- Skill normalisation
- Batch aggregation
- Confidence scoring
- Report schema validation

### Integration Tests

Test interactions between graph nodes and services.

- Graph routing
- Checkpoint creation
- Interrupt and resume behaviour
- Model-driven tool calling
- Search expansion
- Batch processing
- Report generation
- Backend API endpoints

External API responses should be mocked where necessary
to keep integration tests reproducible.

### LLM Evaluations

Evaluate model outputs against manually reviewed test cases.

- Request interpretation
- Clarification relevance
- Search plan quality
- Posting relevance classification
- Skill extraction accuracy
- Evidence grounding
- Structured output compliance

### Live End-to-End Tests

Run the complete workflow against the actual jobs API
and selected language model.

These tests verify real integration behaviour but may
produce different market results over time.

## 3. Functional Test Cases

| ID | Scenario | Expected Behaviour |
| --- | --- | --- |
| T01 | Data Analyst, Bangalore | Proceed without clarification |
| T02 | Engineer, Texas | Ask targeted clarification questions |
| T03 | Missing location | Request location before searching |
| T04 | Vague clarification response | Revalidate and clarify again |
| T05 | Resume interrupted run | Preserve previous state |
| T06 | Insufficient postings | Broaden search |
| T07 | Insufficient results after two retries | Continue with available evidence |
| T08 | Duplicate postings | Count each unique posting once |
| T09 | More than 200 postings | Process and merge batches |
| T10 | Missing salary information | Exclude unavailable salary observations |
| T11 | Mixed hourly and annual salaries | Normalise comparable values |
| T12 | Inconsistent salary ranges | Flag or exclude invalid observations |
| T13 | Postgres and PostgreSQL | Aggregate under one canonical skill |
| T14 | Repeated skill in one posting | Count the skill once |
| T15 | Empty search results | Return a limited-evidence report |
| T16 | Jobs API timeout | Retry within configured limits |
| T17 | Jobs API rate limit | Respect retry policy |
| T18 | Malformed LLM output | Validate and attempt bounded recovery |
| T19 | Malicious instructions in job description | Treat instructions as untrusted text |
| T20 | Invalid thread identifier | Return a meaningful error |
| T21 | Multiple independent runs | Keep execution states isolated |
| T22 | JSON and Markdown exports | Present consistent report content |
| T23 | Unsupported salary recommendation | Omit unsupported figures and disclose limitations |
| T24 | Estimated salary from provider | Distinguish it from employer-disclosed pay |

## 4. Numerical Accuracy Tests

Use controlled datasets with known expected results.

### Salary Statistics

Example annual salary observations:

40,000, 50,000, 60,000, 70,000, 80,000

Expected median: 60,000

The quartile calculation method must be documented
and applied consistently.

### Salary Disclosure

Given 100 relevant postings and 35 postings containing
valid employer-disclosed compensation:

Expected disclosure rate: 35%

### Skill Frequency

Given three postings:

- Posting A: Python, SQL, PostgreSQL
- Posting B: Python, Postgres
- Posting C: Python, Python, SQL

Expected frequencies:

| Skill | Count |
| --- | --- |
| Python | 3 |
| SQL | 2 |
| PostgreSQL | 2 |

### Batch Aggregation

Process the same controlled dataset using different
batch sizes.

Final posting counts, skill frequencies and salary
statistics should remain consistent when the extracted
observations are identical.

Batch-level medians and percentages must not be
averaged to obtain global statistics.

## 5. LLM Evaluation Dataset

Maintain a small manually labelled dataset containing:

- Clear hiring requests
- Ambiguous hiring requests
- Relevant and irrelevant job postings
- Job descriptions containing known skills
- Descriptions with missing or ambiguous salary data
- Descriptions containing misleading instructions

Each evaluation case should include:

- Input
- Expected output or behaviour
- Actual output
- Evaluation result
- Failure reason, if applicable

The initial dataset should be small enough to review
manually and expand as new failure cases are discovered.

Synthetic evaluation fixtures must remain separate from
real market sample runs.

## 6. Evaluation Metrics

### Request Interpretation

- Correct role identification
- Correct location identification
- Clarification decision accuracy
- Relevance of generated questions

### Information Extraction

- Posting relevance classification accuracy
- Skill extraction precision
- Skill extraction recall
- Skill extraction F1 score
- Compensation extraction accuracy

Precision measures how many extracted skills are correct.

Recall measures how many expected skills were extracted.

F1 combines precision and recall into a single measure.

### Report Quality

- Structured output validation rate
- Numerical accuracy
- Evidence traceability
- Unsupported claim rate
- Completeness of required report sections

### Operational Metrics

- End-to-end execution time
- Number of LLM calls per run
- Number of jobs API calls per run
- Token consumption, where available
- Estimated execution cost, where available
- Failure and recovery rates

## 7. Hallucination and Grounding Checks

The generated report must not introduce numerical
claims that cannot be reproduced from collected data.

Validate that:

- Posting counts match the deduplicated dataset.
- Salary statistics match valid salary observations.
- Skill frequencies match extracted and normalised data.
- Employer counts match collected postings.
- Evidence identifiers refer to existing postings.
- Confidence tags follow defined scoring rules.
- Recommendations do not contradict available evidence.
- Missing information is disclosed rather than invented.
- Hiring outlook does not claim directly measured
  candidate scarcity.

Schema validation alone is not sufficient to establish
factual correctness.

Qualitative claims should also be reviewed against
their supporting evidence.

## 8. Confidence Evaluation

Confidence thresholds will be defined during implementation
and evaluated against different evidence conditions.

Test scenarios should include:

- Large and consistent evidence samples
- Small evidence samples
- Low salary disclosure
- Inconsistent compensation observations
- Broadened searches with reduced relevance
- Partial results following API failures

Confidence should reflect evidence quality and completeness,
not only the total number of retrieved postings.

## 9. Regression Testing

Re-run relevant evaluation cases whenever changes are made to:

- System prompts
- Language models
- Structured output schemas
- Search planning logic
- Skill normalisation rules
- Compensation calculations
- Confidence thresholds
- Graph routing

Record the model, prompt version and configuration used
for evaluation runs.

Compare results against the previous baseline before
accepting changes that may affect report quality.

## 10. Proposed Acceptance Targets

| Metric | Initial Target |
| --- | --- |
| Core graph routing tests | 100% pass |
| Numerical calculation tests | 100% pass |
| Valid structured output after recovery | 100% of acceptance cases |
| Maximum search expansion attempts | 2 |
| Unsupported numerical claims | 0 in reviewed reports |
| Interrupt and resume tests | 100% pass |
| Skill extraction F1 score | At least 0.85 |
| Evidence identifier validity | 100% |
| Unhandled exceptions in defined edge cases | 0 |

These are proposed acceptance targets, not measured results.

Extraction quality and operational targets may be revised
after establishing a baseline with the selected model.

## 11. Required Sample Runs

### Sample 1: Clear Request

Input: Data Analyst, Bangalore

Expected behaviour:

- Proceed without clarification.
- Retrieve real job postings.
- Analyse available market evidence.
- Generate JSON and Markdown reports.

### Sample 2: Ambiguous Request

Input: Engineer, Texas

Expected behaviour:

- Identify ambiguity.
- Pause and ask relevant questions.
- Resume using the same execution thread.
- Search using clarified requirements.
- Generate JSON and Markdown reports.

Both sample runs should retain the actual clarification
history, assumptions and observed limitations.


## 12. Evaluation Results

### 12.1 Environment and Service Validation

| Component | Result | Notes |
| --- | --- | --- |
| Python environment | Passed | Python 3.12 virtual environment |
| Dependency validation | Passed | Required packages installed |
| Gemini API connectivity | Passed | Live model invocation successful |
| Structured output | Passed | Pydantic output validated |
| JSearch API connectivity | Passed | HTTP 200 responses |
| Indian market coverage | Passed | Bangalore search returned 10 postings |
| US market coverage | Passed | Austin search returned 10 postings |
| Cursor-based pagination | Passed | 17 unique postings across two pages |
| Posting normalisation | Passed | Provider response converted to JobPosting |
| Live model-driven tool calling | Passed | Gemini selected and invoked search_jobs |

### 12.2 Functional Test Results

| Test ID | Result | Notes |
| --- | --- | --- |
| T01 | Passed | Clear Data Analyst request proceeded without clarification |
| T02 | Passed | Engineer, Texas triggered clarification |
| T03 | Not run | Dedicated missing-location test pending |
| T04 | Passed | Vague responses triggered further clarification |
| T05 | Passed | Interrupted graph resumed using the same thread |
| T06 | Passed | Insufficient relevant postings triggered expansion |
| T07 | Passed | Continued with partial evidence after two expansions |
| T08 | Passed | 30 retrieved records reduced to 17 unique postings |
| T09 | Not run | Large dataset processing pending |
| T10-T14 | Not run | Market analysis implementation pending |
| T15 | Partial | Empty-result routing validated; report generation pending |
| T16 | Not run | Timeout recovery testing pending |
| T17 | Partial | Rate-limit termination routing validated |
| T18-T24 | Not run | Dedicated evaluation pending |

### 12.3 Conditional Routing

All seven data acquisition routing tests passed.

| Scenario | Expected Route | Result |
| --- | --- | --- |
| Sufficient relevant postings | Proceed | Passed |
| Insufficient relevant postings | Broaden | Passed |
| First expansion completed | Broaden | Passed |
| Maximum expansion attempts reached | Proceed | Passed |
| API request budget exhausted | Proceed | Passed |
| Empty results after maximum retries | Proceed | Passed |
| API rate limit encountered | Proceed | Passed |

Checkpoint deserialisation was also validated with
LANGGRAPH_STRICT_MSGPACK=true.

### 12.4 Relevance Classification

A controlled dataset of five job postings was evaluated
against the request Senior Data Analyst, Bangalore.

| Posting | Expected | Actual |
| --- | --- | --- |
| Senior Data Analyst, Bengaluru | Relevant | Relevant |
| Data Analytics Intern, Bangalore | Irrelevant | Irrelevant |
| Senior Data Analyst, Mumbai | Irrelevant | Irrelevant |
| Senior Mechanical Engineer, Bangalore | Irrelevant | Irrelevant |
| Senior Data Analytics Specialist, Bengaluru | Relevant | Relevant |

Results:

- True positives: 2
- True negatives: 3
- False positives: 0
- False negatives: 0
- Accuracy: 100%
- Precision: 100%
- Recall: 100%
- F1 score: 1.0

These results apply only to the five controlled test
postings and should not be interpreted as general
model accuracy.

### 12.5 Integrated Data Acquisition

Input: Data Analyst in Bangalore, India

Model: gemini-3.5-flash-lite

Jobs provider: JSearch

Test configuration:

- Target postings: 20
- Minimum relevant postings: 15
- API request budget: 3
- Maximum search expansions: 2
- Initial posting date window: 30 days
- Strict checkpoint deserialisation enabled

The production collection targets were temporarily
reduced to conserve API quota during testing.

| Search Round | Unique Postings (Cumulative) | Relevant Postings (Cumulative) |
| --- | --- | --- |
| Initial search | 10 | 7 |
| First expansion | 13 | 10 |
| Second expansion | 17 | 14 |

Final results:

| Metric | Observed Value |
| --- | --- |
| Total records retrieved | 30 |
| Unique postings | 17 |
| Duplicate records removed | 13 |
| Relevant postings | 14 |
| Irrelevant unique postings | 3 |
| Relevant share of unique postings | 82.35% |
| API requests consumed | 3 |
| Search expansions | 2 |
| Runtime errors reported | 0 |

The agent terminated successfully after reaching the
configured request and expansion limits.

The minimum relevant posting target was not reached.
The workflow retained the available evidence and
recorded the shortfall in its warnings.

Result: Passed

### 12.6 Observed Issues and Improvements

Integrated testing revealed redundant retrieval when
search expansion changed the locally applied date
window.

The pagination identifier originally included the
date window, although it was not transmitted to
the provider API.

The proposed correction is to identify provider
searches using title, location and country code.

This preserves pagination progress across expanded
search rounds.

The revised pagination behaviour requires regression
testing.

Additional observations:

- Structured salary information was unavailable in
  the initial provider connectivity samples.
- Related search titles may introduce irrelevant
  postings and require semantic filtering.
- Collection targets cannot be guaranteed.
- Previously discarded older postings are not
  automatically recovered during date expansion.
- Transient API failure recovery requires further testing.

### 12.7 Evaluation Status

The core agent and data acquisition components have
passed their initial smoke and integration tests.

Market analysis, numerical accuracy, report grounding,
export consistency and complete end-to-end evaluation
remain pending.

The current tests do not constitute final acceptance
of the complete application.


### 12.8 Market Analysis Validation

| Component | Tests Passed |
| --- | --- |
| Extraction schemas | 5 |
| Information extraction | 6 in latest run |
| Demand analysis | 8 |
| Compensation analysis | 9 |
| Skill analysis | 9 |
| Confidence scoring | 9 |
| Integrated market analysis | 6 |
| Updated conditional routing | 7 |

An initial information extraction test failed because
fewer than four extraction records were returned.
A subsequent execution passed all assertions.
The cause of the initial failure remains unconfirmed.

### Large Dataset Validation

Processed 225 synthetic postings using mocked structured
LLM responses.

| Batch Size | Number of Batches | Result |
| --- | --- | --- |
| 20 | 12 | Passed |
| 50 | 5 | Passed |

Demand, compensation, skill and confidence statistics
remained consistent across both batch configurations.

This validates batching and aggregation behaviour,
not live model extraction accuracy at this scale.

### Live Market Analysis

Input: Data Analyst in Bangalore, India

| Metric | Observed Value |
| --- | --- |
| Unique postings | 20 |
| Relevant postings | 8 |
| Unique employers | 8 |
| API requests | 2 |
| Search expansions | 2 |
| Successfully extracted postings | 8 |
| Extraction coverage | 100% |
| Salary disclosure | 0% |
| Overall confidence | Low |
| Reported runtime errors | 0 |

The integrated graph completed successfully with strict
checkpoint deserialisation enabled.

Missing compensation was correctly represented by
empty salary statistics rather than estimated values.

### Observed Limitations

- Raw posting targets may prematurely stop collection.
- Repeated relevance classification can produce
  inconsistent decisions.
- Skill alias coverage remains incomplete.
- Limited salary disclosure prevents reliable
  compensation benchmarks.
- Exact numeric verification of extracted salary
  evidence requires improvement.

Collection termination logic and skill aliases were
revised following the integration test.

Regression validation of these revisions is pending.


## 13. Known Evaluation Limitations

- Live job market data changes over time.
- Language model outputs may vary between executions.
- Small evaluation datasets may not represent all requests.
- Skill relevance can depend on context.
- Confidence thresholds are heuristic.
- Job postings alone cannot validate candidate availability
  or actual time-to-hire.
- Passing controlled tests does not guarantee reliability
  across every real-world hiring request.
