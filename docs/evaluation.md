# Testing and Evaluation

Status: Core and application integration validated.
Reliability regression testing and both required live samples completed.
Final repository audit and demonstration recording remain pending.

## 1. Objectives

The evaluation process verifies that the agent:

- Follows the intended graph workflow.
- Pauses and resumes execution correctly.
- Retrieves relevant job postings.
- Produces accurate and reproducible statistics.
- Generates evidence-backed recommendations.
- Handles failures without producing misleading results.
- Produces consistent JSON and Markdown reports.

Testing covers conventional software behaviour,
language model output quality and live service integration.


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
- Report consistency and export

### Integration Tests

Test interactions between graph nodes and services.

- Graph routing
- Checkpoint creation and restoration
- Interrupt and resume behaviour
- Model-driven tool calling
- Search expansion
- Batch processing
- Market analysis
- Final report generation
- Backend API endpoints

External API responses are mocked where appropriate
to keep integration tests reproducible.

Backend endpoint, report download, retry and clarification-session tests
have passed using controlled fixtures. Browser clarification was tested
with a mock backend; final live clarification was verified through the CLI.

### LLM Evaluations

Evaluate model outputs against manually reviewed test cases.

- Request interpretation
- Clarification relevance
- Search plan quality
- Posting relevance classification
- Skill extraction accuracy
- Compensation extraction accuracy
- Evidence grounding
- Structured output compliance

Initial controlled evaluations have been completed.

A broader manually labelled evaluation dataset and
systematic extraction accuracy measurements remain pending.

### Live End-to-End Tests

Run the complete workflow against the actual jobs API
and selected language model.

Live tests verify real integration behaviour but may
produce different market results over time.

Reduced request budgets are used for integration testing
to conserve the available jobs API quota.

Development runs remain separate from final
submission sample runs.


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
| T16 | Jobs API timeout | Apply bounded recovery where possible |
| T17 | Jobs API rate limit | Stop further collection and report limitations |
| T18 | Malformed LLM output | Validate and attempt bounded recovery |
| T19 | Malicious instructions in job description | Treat instructions as untrusted text |
| T20 | Invalid thread identifier | Return a meaningful error |
| T21 | Multiple independent runs | Keep execution states isolated |
| T22 | JSON and Markdown exports | Present consistent report content |
| T23 | Unsupported salary recommendation | Omit unsupported figures and disclose limitations |
| T24 | Estimated salary from provider | Distinguish it from employer-disclosed pay |
| T25 | Invalid evidence identifier | Reject inconsistent report evidence |
| T26 | Incorrect evidence count | Reject inconsistent supporting counts |
| T27 | Insufficient hiring outlook evidence | Return a cautious Low-confidence outlook |
| T28 | Requested salary currency unavailable | Avoid substituting an unrelated currency |
| T29 | Clarification limit reached | Terminate without uncontrolled clarification loops |
| T30 | API request budget exhausted | Continue using available evidence |
| T31 | Missing extraction results | Preserve valid results and report incomplete coverage |
| T32 | Final report checkpoint restoration | Restore the complete validated report |

The original test identifiers are retained.

Additional cases cover behaviour introduced during
market analysis and report generation.


## 4. Numerical Accuracy Tests

Controlled datasets with known expected results are used
to verify deterministic numerical calculations.

### Salary Statistics

Annual salary observations:

40,000, 50,000, 60,000, 70,000, 80,000

| Metric | Expected | Actual | Result |
| --- | ---: | ---: | --- |
| Median | 60,000 | 60,000 | Passed |
| 25th percentile | 50,000 | 50,000 | Passed |
| 75th percentile | 70,000 | 70,000 | Passed |

Percentiles are calculated using inclusive linear
interpolation.

For a sorted dataset of size n, the percentile position
is calculated using (n - 1) multiplied by the percentile
fraction.

### Salary Annualisation

The following annualisation factors are used:

| Period | Factor |
| --- | ---: |
| Hourly | 2080 |
| Daily | 260 |
| Weekly | 52 |
| Monthly | 12 |
| Annual | 1 |

Controlled tests validated salary annualisation,
currency separation and invalid observation exclusion.

Annualisation uses documented working-period assumptions.

Different currencies are not combined into a single
salary distribution.

### Salary Disclosure

Given 100 relevant postings and 35 postings containing
valid employer-disclosed compensation:

| Metric | Expected | Actual |
| --- | ---: | ---: |
| Disclosure rate | 35% | 35% |

Result: Passed.

Salary disclosure and comparable salary sample size are
reported independently.

An explicitly disclosed salary may be excluded from
midpoint statistics if its range, currency or payment
period is incomplete.

### Skill Frequency

Given three postings:

- Posting A: Python, SQL, PostgreSQL
- Posting B: Python, Postgres
- Posting C: Python, Python, SQL

| Skill | Expected Count | Actual Count | Frequency |
| --- | ---: | ---: | ---: |
| Python | 3 | 3 | 100% |
| SQL | 2 | 2 | 66.67% |
| PostgreSQL | 2 | 2 | 66.67% |

Result: Passed.

Repeated skill mentions do not increase the count
for an individual posting.

Postgres and PostgreSQL are aggregated under the
same canonical skill.

### Batch Aggregation

The same dataset of 225 synthetic postings was processed
using batch sizes of 20 and 50.

Mocked structured model responses were used to keep
the extracted observations identical.

Demand, compensation, skill and confidence statistics
remained consistent across both configurations.

Result: Passed.

Batch-level medians and percentages are not averaged
to obtain global statistics.


## 5. LLM Evaluation Dataset

Maintain a manually labelled evaluation dataset containing:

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

Initial controlled fixtures have been created for
request interpretation, relevance classification
and information extraction.

The current relevance dataset contains five manually
classified postings.

Initial extraction tests use controlled descriptions
with known skills and salary information.

A broader reusable evaluation dataset remains pending.

Synthetic evaluation fixtures must remain separate from
real market sample runs.


## 6. Evaluation Metrics

### Request Interpretation

- Correct role identification
- Correct location identification
- Clarification decision accuracy
- Relevance of generated questions

Initial clear and ambiguous request cases have passed.

A comprehensive interpretation accuracy rate has not
yet been measured.

### Information Extraction

- Posting relevance classification accuracy
- Skill extraction precision
- Skill extraction recall
- Skill extraction F1 score
- Compensation extraction accuracy
- Extraction coverage

Precision measures how many extracted skills are correct.

Recall measures how many expected skills were extracted.

F1 combines precision and recall into a single measure.

Extraction coverage measures the proportion of relevant
postings for which a structured extraction was accepted.

Coverage does not measure semantic extraction accuracy.

### Report Quality

- Structured output validation rate
- Numerical accuracy
- Evidence traceability
- Unsupported claim rate
- Completeness of required report sections

Controlled tests validate deterministic calculations,
required report categories and evidence consistency.

Independent semantic verification of all live report
claims remains pending.

### Operational Metrics

- End-to-end execution time
- Number of LLM calls per run
- Number of jobs API calls per run
- Token consumption, where available
- Estimated execution cost, where available
- Failure and recovery rates

Jobs API request counts and search expansion counts
are currently recorded in the graph state and final reports.

Systematic timing, token usage and cost benchmarking
remain pending.


## 7. Hallucination and Grounding Checks

The generated report must not introduce numerical claims
that cannot be reproduced from collected data.

### Implemented Safeguards

- Generate statistical findings using deterministic Python.
- Associate extracted observations with posting identifiers.
- Reject unknown and duplicate model-generated identifiers.
- Verify quoted salary evidence against original posting text and
  deterministically check extracted numeric values, currency and period.
- Exclude invalid or incomplete comparable salary observations.
- Separate employer-disclosed and provider-estimated salaries.
- Calculate skill frequencies from per-posting evidence.
- Assign confidence using deterministic thresholds.
- Withhold numerical salary recommendations when evidence
  confidence is Low.
- Generate JSON and Markdown from the same MarketReport.

### Report Validation

Final report validation checks that:

- Required insight categories are present.
- Required recommendation categories are present.
- Evidence identifiers refer to existing postings.
- Supporting evidence counts are consistent.
- Demand counts match the evidence registry.
- Compensation and skill analysis counts are consistent.
- Run notes match the underlying analysis.
- Skill percentages match their supporting counts.

The report generation layer does not independently
invent numerical market statistics.

### Remaining Grounding Work

Numerical salary validation and bounded structured-output recovery are
implemented and covered by regression tests. The remaining work is:

- Independently verify original source-page salary disclosures and context.
- Evaluate skill extraction precision and recall on a broader labelled dataset.
- Evaluate malicious or misleading posting descriptions.
- Review semantic relevance and extraction accuracy across live samples.
- Retain original salary quotations in exported evidence for easier auditing.

Schema validation alone is not sufficient to establish factual correctness.
Hiring outlook must not claim directly measured candidate scarcity or time-to-hire.


## 8. Confidence Evaluation

Confidence thresholds are implemented in
src/analysis/confidence.py.

Confidence is evaluated independently for demand,
compensation and skills.

| Analysis | High Count | High Coverage | Medium Count | Medium Coverage |
| --- | ---: | ---: | ---: | ---: |
| Demand | 50 | 80% | 15 | 50% |
| Compensation | 20 | 40% | 5 | 15% |
| Skills | 50 | 90% | 15 | 70% |
| Individual skill | 20 | 90% | 5 | 70% |

Both count and coverage requirements must be satisfied.

Coverage definitions are documented in ADR-011.

Overall report confidence is determined using the
weakest major evidence category.

Missing comparable compensation evidence reduces
overall confidence to Low.

### Controlled Confidence Tests

| Scenario | Result |
| --- | --- |
| High-confidence evidence | Passed |
| Medium-confidence evidence | Passed |
| Small evidence sample | Passed |
| Large sample with low coverage | Passed |
| Threshold boundaries | Passed |
| Individual skill confidence | Passed |
| Empty evidence | Passed |
| Combined high-confidence analysis | Passed |
| Missing compensation limitation | Passed |

All nine confidence tests passed.

### Live Confidence Observations

Production runs with sufficient relevant posting counts
still received Low overall confidence because comparable
salary evidence remained limited.

Individual demand and skill findings retained their
independent confidence levels.

The current confidence system measures evidence
support and completeness.

It is not a statistically calibrated probability
of factual correctness.


## 9. Regression Testing

Re-run relevant evaluation cases whenever changes
are made to:

- System prompts
- Language models
- Structured output schemas
- Search planning logic
- Skill normalisation rules
- Compensation calculations
- Confidence thresholds
- Graph routing
- Checkpoint schema registration
- Report composition and validation
- Application interface behaviour

Use deterministic fixtures and mocked model responses
where external services are unnecessary.

Live regression runs should use reduced API budgets
unless broader market sampling is specifically required.

Record the model, relevant configuration and observed
results for significant evaluation runs.

Compare results against previous baselines before
accepting changes that may affect report quality.

Dedicated fetch recovery, routing, provider response and search-selection
regressions have passed. Exhaustive pagination-cycle and collection
termination coverage is not claimed.

Systematic prompt-version tracking is not yet implemented.


## 10. Proposed Acceptance Targets

| Metric | Target | Current Status |
| --- | --- | --- |
| Core graph routing tests | 100% pass | Passed for current controlled cases |
| Numerical calculation tests | 100% pass | Passed for current controlled cases |
| Valid structured output after recovery | 100% of acceptance cases | Controlled recovery tests passed; live recovery observed; exhaustion remains possible |
| Maximum search expansion attempts | 2 | Validated |
| Unsupported numerical claims | 0 in reviewed reports | Final semantic review pending |
| Interrupt and resume tests | 100% pass | Controlled session tests and final live CLI sample passed |
| Skill extraction F1 score | At least 0.85 | Not yet measured |
| Evidence identifier validity | 100% | Passed for controlled fixtures and both final sample reports |
| Unhandled exceptions in defined edge cases | 0 | Defined recovery cases passed; comprehensive failure coverage not established |

These are acceptance targets rather than claims of
general production reliability.

Passing currently implemented tests does not establish
that every acceptance target has been achieved.

Extraction quality and operational targets may be revised
after establishing a broader evaluation baseline.


## 11. Required Sample Runs

Both submission samples were generated from actual JSearch and Gemini
execution on 2026-12-14, not synthetic fixtures. Both were verified locally
using Pydantic, report validation and Markdown re-rendering without API calls.

### Sample 1: Clear Request

Input: Data Analyst, Bangalore

Status: Completed and verified.

- No clarification required.
- 57 collected postings; 37 relevant and analysed postings.
- Output: `samples/clear_request/report.json` and `samples/clear_request/report.md`.
- This run predates the final intake and search-selection corrections.

### Sample 2: Ambiguous Request

Input: Engineer, Texas

Status: Completed and verified after earlier failed attempts.

The agent asked: What job role are you looking to hire for?

Answer: Senior Software Engineer in Austin, Texas, United States. Any work
arrangement is acceptable. Use USD for compensation.

- One clarification round; same-thread resumption.
- 55 collected postings; 50 relevant and analysed postings.
- Output: `samples/ambiguous_request/report.json` and `samples/ambiguous_request/report.md`.
- Final run includes the intake normalisation and approved-query fallback fixes.

Both reports retain execution warnings, assumptions, supporting identifiers
and source URLs. Detailed results and limitations are recorded in section 12.


## 12. Evaluation Results

### 12.1 Environment and Service Validation

| Component | Result | Notes |
| --- | --- | --- |
| Python environment | Passed | Python 3.12 virtual environment |
| Dependency validation | Passed | Required core packages installed |
| Gemini API connectivity | Passed | Live model invocation successful |
| Structured output | Passed | Pydantic output validated |
| JSearch API connectivity | Passed | HTTP 200 responses |
| Indian market connectivity | Passed | Bangalore search returned 10 postings |
| US market connectivity | Passed | Austin search returned 10 postings |
| Cursor-based pagination | Passed | Initial test returned 17 unique postings across two pages |
| Posting normalisation | Passed | Provider response converted to JobPosting |
| Live model-driven tool calling | Passed | Gemini selected the search_jobs tool |

These are initial service connectivity results,
not guarantees of ongoing service availability.

Subsequent provider-response and fetch-recovery regression tests passed;
these do not establish exhaustive pagination coverage.


### 12.2 Functional Test Results

Status definitions:

- Passed: Available tests verified the stated behaviour.
- Partial: Some aspects were validated; additional tests remain.
- Not run: Dedicated validation has not been completed.

| Test ID | Result | Notes |
| --- | --- | --- |
| T01 | Passed | Clear Data Analyst request proceeded without clarification |
| T02 | Passed | Engineer, Texas triggered clarification |
| T03 | Passed | Controlled intake tests cover missing essential fields, including location |
| T04 | Passed | Vague responses triggered further clarification in initial testing |
| T05 | Passed | Interrupted graph resumed using the same thread |
| T06 | Passed | Insufficient relevant postings triggered expansion |
| T07 | Passed | Continued with partial evidence after two expansions |
| T08 | Passed | 30 retrieved records reduced to 17 unique postings in initial integration |
| T09 | Passed | 225 postings processed using mocked extraction responses |
| T10 | Passed | Missing compensation handled without invented salary values |
| T11 | Passed | Annualisation verified with controlled salary fixtures |
| T12 | Passed | Invalid and reversed salary ranges excluded |
| T13 | Passed | Postgres and PostgreSQL aggregated |
| T14 | Passed | Repeated skills counted once per posting |
| T15 | Partial | Empty-evidence reporting and routing tested independently; full empty-search integration not established |
| T16 | Passed | Mocked transport timeout and bounded HTTP retry recovery tested |
| T17 | Passed | HTTP 429 stop behaviour and conditional termination tested |
| T18 | Passed | Controlled structured recovery and missing/invalid identifier handling tested; exhaustion remains possible |
| T19 | Not run | Prompt-injection evaluation pending |
| T20 | Passed | Backend invalid run handling tested |
| T21 | Passed | Independent sessions and concurrent resume protection tested in controlled cases |
| T22 | Passed | JSON and Markdown content and file exports validated |
| T23 | Passed | Unsupported salary recommendations withheld in controlled and live tests |
| T24 | Passed | Estimated and unverified salaries excluded from disclosed statistics |
| T25 | Passed | Unknown report evidence identifiers rejected |
| T26 | Passed | Incorrect supporting evidence counts rejected |
| T27 | Passed | Insufficient evidence produced a cautious Low-confidence outlook |
| T28 | Passed | Currency mismatch prevented unsupported salary recommendations |
| T29 | Passed | Controlled clarification limit and session tests passed |
| T30 | Passed | Conditional routing and bounded live integration validated |
| T31 | Passed | Recovery retains valid results and retries missing identifiers; partial reporting tested |
| T32 | Passed | Complete MarketReport restored from checkpointed state |

Of the 32 functional scenarios, 30 are Passed, one is Partial (T15),
and one is Not run (T19). These are scenario-level statuses, not
a count of individual assertions or test suites.

A Passed status does not imply comprehensive validation
of every possible variation of the scenario.


### 12.3 Conditional Routing

All seven data acquisition routing tests passed.

| Scenario | Expected Route | Result |
| --- | --- | --- |
| Sufficient relevant postings | extract | Passed |
| Insufficient relevant postings | broaden | Passed |
| First expansion completed | broaden | Passed |
| Maximum expansion attempts reached | extract | Passed |
| API request budget exhausted | extract | Passed |
| Empty results after maximum retries | extract | Passed |
| API rate limit encountered | extract | Passed |

The latest routing tests use the final graph node names.

The temporary ready node has been removed.

Checkpoint deserialisation was validated with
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

These metrics measure posting relevance classification,
not skill extraction accuracy.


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

Production collection targets were temporarily
reduced to conserve API quota during testing.

| Search Round | Unique Postings | Relevant Postings |
| --- | ---: | ---: |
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
| Reported runtime errors | 0 |

The agent terminated successfully after reaching the
configured request and expansion limits.

The minimum relevant posting target was not reached.

The workflow retained available evidence and recorded
the shortfall in its warnings.

Result: Passed.

This was an acquisition-stage integration test rather
than a complete final report execution.


### 12.6 Observed Issues and Improvements

Initial integrated testing revealed redundant retrieval
when search expansion changed the locally applied
posting date window.

The pagination identifier originally included the
date window, although this parameter was not transmitted
to the provider API.

The revised identifier uses title, location and
country code to preserve provider pagination progress
across expanded date windows.

Provider response and fetch recovery tests now cover malformed responses,
cursor handling and bounded execution; exhaustive pagination is not claimed.

Later market analysis testing also identified premature
collection termination when the preferred raw posting
target was reached before the relevant posting threshold.

The collection condition was revised to allow further
retrieval during bounded expansion.

Further live runs exceeded the minimum relevant
posting threshold.

Routing and fetch recovery tests passed. A dedicated exhaustive test of
all raw-target termination variations is not established.

Additional observations:

- Structured salary fields were unavailable in the
  initial provider connectivity samples.
- Related search titles may introduce irrelevant postings.
- Collection targets cannot be guaranteed.
- Previously discarded older postings are not automatically
  recovered during date expansion.
- Reclassifying existing postings can produce inconsistent
  relevance decisions. Per-run relevance caching now avoids
  reclassifying resolved posting identifiers.
- Skill alias coverage remains incomplete.
- Transient jobs API recovery is implemented and tested; provider
  outages and exhausted model retries can still reduce evidence.


### 12.7 Information Extraction and Market Analysis

| Component | Tests Passed |
| --- | ---: |
| Extraction schemas | 5 |
| Information extraction | 6 in latest run |
| Demand analysis | 8 |
| Compensation analysis | 9 |
| Skill analysis | 9 |
| Confidence scoring | 9 |
| Integrated market analysis | 6 |

An initial information extraction test failed because
fewer than four extraction records were returned.

A subsequent execution passed all assertions.

The cause of the initial failure remains unconfirmed.

Controlled tests validated salary evidence rejection,
salary range consistency, skill deduplication,
statistical calculations and missing data handling.

Bounded recovery from incomplete structured extraction responses is
implemented. Valid results are retained, only missing identifiers are
retried, and unresolved coverage is disclosed after retry exhaustion.


### 12.8 Large Dataset and Live Market Analysis

#### Large Dataset Validation

Processed 225 synthetic postings using mocked
structured LLM responses.

| Batch Size | Number of Batches | Result |
| --- | ---: | --- |
| 20 | 12 | Passed |
| 50 | 5 | Passed |

Demand, compensation, skill and confidence statistics
remained consistent across both batch configurations.

This validates batching and aggregation behaviour.

It does not validate live model extraction accuracy
across 225 real postings.

#### Live Market Analysis

Input: Data Analyst in Bangalore, India

| Metric | Observed Value |
| --- | --- |
| Unique postings | 20 |
| Relevant postings | 8 |
| Unique employers | 8 |
| API requests | 2 |
| Search expansions | 2 |
| Successfully analysed postings | 8 |
| Extraction coverage | 100% |
| Salary disclosure | 0% |
| Overall confidence | Low |
| Reported runtime errors | 0 |

The integrated market analysis graph completed
successfully with strict checkpoint deserialisation enabled.

Missing compensation was represented by empty salary
statistics rather than estimated values.

Observed technical skill frequencies:

| Skill | Supporting Postings | Frequency |
| --- | ---: | ---: |
| Power BI | 4 | 50% |
| Python | 4 | 50% |
| SQL | 4 | 50% |
| Microsoft Excel | 3 | 37.5% |
| Tableau | 3 | 37.5% |

This run revealed insufficient relevant evidence,
repeated relevance classification and incomplete
skill alias coverage.

The raw collection condition and several skill aliases
were subsequently revised.

Subsequent relevance-cache and skill-normalisation regression tests passed.


### 12.9 Final Report Generation

| Component | Tests Passed |
| --- | ---: |
| Report schemas | 8 |
| Market insights | 9 |
| Recommendations and outlook | 10 |
| Report exporters | 9 |
| Final report assembly | 10 |

Controlled report tests verified:

- Required report categories.
- Evidence identifier validity.
- Supporting evidence count consistency.
- Deterministic demand and compensation findings.
- Grounded skill frequencies.
- Brief summary composition.
- Missing evidence handling.
- All supported hiring outlook classifications.
- Currency mismatch safeguards.
- Clarification history preservation.
- Execution metrics and run notes.
- JSON serialisation and restoration.
- Markdown rendering and external text escaping.
- UTF-8 file export and Unicode preservation.

Unknown evidence identifiers and inconsistent
supporting evidence counts were rejected.

Missing compensation correctly prevented unsupported
numerical salary recommendations.

These tests verify the implemented report structure
and deterministic composition rather than independent
semantic accuracy of all extracted information.


### 12.10 Production CLI Validation

Date: 2026-12-14

Model: gemini-3.5-flash-lite

Provider: JSearch

Production configuration:

- Preferred collection target: 100 postings
- Minimum relevant postings: 30
- API request budget: 10
- Maximum search expansions: 2

Three live CLI executions generated complete
market reports.

| Metric | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| Unique postings | 36 | 54 | 58 |
| Relevant postings | 31 | 35 | 42 |
| Identifiable employers | 29 | 33 | 42 |
| Analysed postings | 31 | 35 | 42 |
| Extraction coverage | 100% | 100% | 100% |
| API requests | 4 | 7 | 7 |
| Search expansions | 0 | 1 | 1 |
| Comparable salary observations | 2 | 3 | 5 |
| Salary disclosure | 6.45% | 8.57% | 14.29% |
| Overall confidence | Low | Low | Low |
| Hiring outlook | Competitive | Competitive | Competitive |
| Report export | Passed | Passed | Passed |

All executions exceeded the minimum relevant
posting threshold and remained within the API
request budget.

The first execution received the CLI command itself
as interactive input rather than a clean hiring request.

The intake model still interpreted the intended
Data Analyst, Bangalore request.

The second and third runs used correctly formatted
direct command-line arguments.

These are development runs, not final
submission samples.

#### Observed Technical Skill Consistency

| Skill | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| SQL | 74.19% | 65.71% | 73.81% |
| Python | 51.61% | 48.57% | 47.62% |
| Power BI | 35.48% | 48.57% | 52.38% |
| Microsoft Excel | 35.48% | 40.00% | 38.10% |
| Tableau | 19.35% | 34.29% | 35.71% |

The same five leading technical skills appeared
across all three runs.

Individual frequencies varied because retrieval
and language model processing were not identical.

These observations are useful preliminary consistency
evidence but do not constitute a controlled
repeatability experiment.

#### Observed Compensation Evidence

| Metric | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| Currency | INR | INR | INR |
| Annual median midpoint | 478,000 | 750,000 | 800,000 |
| 25th percentile | 317,000 | 715,000 | 680,000 |
| 75th percentile | 639,000 | 775,000 | 870,000 |
| Comparable observations | 2 | 3 | 5 |
| Compensation confidence | Low | Low | Low |

The values above are pipeline-generated observations
recorded during development.

They have not been independently verified against
all original numerical salary evidence.

The agent withheld numerical salary recommendations
because compensation confidence was Low.

These values should not be treated as independently
validated market salary benchmarks.

#### Observed Reliability Issues

The first run recorded rejected salary evidence.

The third run recorded an unknown posting identifier
and a missing relevance assessment.

Invalid identifiers were not accepted as evidence.

The graph completed using available information
rather than failing the entire report.

Bounded recovery was subsequently implemented to reduce avoidable
evidence loss. Earlier development results remain unchanged here.

Total jobs API requests across these three
development executions: 18.


### 12.11 Final End-to-End Integration Validation

Date: 2026-12-14

Input: Data Analyst, Bangalore

Model: gemini-3.5-flash-lite

Provider: JSearch

Status: Passed

Test configuration:

| Parameter | Value |
| --- | ---: |
| Preferred collection target | 20 |
| Minimum relevant postings | 15 |
| Maximum jobs API requests | 3 |
| Maximum search expansions | 2 |

Strict checkpoint deserialisation was enabled.

All ten end-to-end integration checks passed.

| Test | Result |
| --- | --- |
| Graph execution completed | Passed |
| API and search expansion limits | Passed |
| Posting deduplication | Passed |
| Relevant posting consistency | Passed |
| Extraction consistency | Passed |
| Market analysis integration | Passed |
| Final report generation | Passed |
| Checkpoint restoration | Passed |
| JSON and Markdown exports | Passed |
| Required report categories | Passed |

#### Live Execution Results

| Metric | Observed Value |
| --- | --- |
| Unique postings | 18 |
| Relevant postings | 15 |
| Relevant share of unique postings | 83.33% |
| Identifiable employers | 15 |
| Successfully analysed postings | 15 |
| Extraction coverage | 100% |
| Jobs API requests | 2 |
| Search expansions | 1 |
| Salary disclosure | 0% |
| Recorded processing errors | 0 |
| Overall confidence | Low |
| Hiring outlook | Competitive |

The configured minimum relevant posting threshold
was reached using two API requests.

Invalid salary evidence was rejected.

Unsupported compensation recommendations were withheld.

The complete MarketReport was restored from checkpointed
state and verified against the generated report.

Both JSON and Markdown exports were successfully
created and checked.

The core agent is functionally complete.


### 12.12 Reliability and Application Regression Results

All 27 distinct offline regression suites passed across the reliability
phase and subsequent targeted fixes. This is a cumulative result, not a
claim that all suites were rerun together after the last patch.

| Area | Suites |
| --- | --- |
| Analysis and reporting | test_analysis, test_compensation, test_confidence, test_demand, test_skills, test_insights, test_recommendations, test_report, test_report_schema, test_exporters |
| Acquisition and routing | test_api_retry, test_fetch_recovery, test_jsearch_responses, test_routing, test_search_selection |
| Extraction and reliability | test_batch_processing, test_extraction_recovery, test_extraction_schema, test_structured_recovery, test_salary_validation, test_relevance_cache, test_skill_normalization, test_limited_evidence |
| Intake and application | test_intake_reliability, test_clarification_sessions, test_api, test_api_reports |

The batch-processing regression initially required fixture updates for the
current structured message and salary-evidence interfaces. After correction,
all six checks passed, including the 225-posting test at batch sizes 20 and 50.

Following the final intake and search-selection patches, seven targeted
suites passed 73 checks: search selection (10), intake reliability (13),
clarification sessions (14), fetch recovery (8), routing (7), report (10)
and limited evidence (11).

| Application check | Result |
| --- | --- |
| Python dependency check and compilation | Passed |
| Frontend ESLint | Passed |
| TypeScript checking | Passed |
| Next.js production build | Passed |
| API sessions, report endpoints and downloads | Passed with controlled fixtures |
| Browser report display | Passed in development |
| Browser clarification and resume | Passed with mock backend |
| Final live clarification and resume | Passed through CLI |

### 12.13 Final Live Sample Results

Date: 2026-12-14. Model: gemini-3.5-flash-lite. Provider: JSearch.
Default production configuration: target 100, minimum relevant 30,
maximum jobs API calls 10, maximum expansions 2, batch size 20.
Strict checkpoint deserialisation enabled.

| Metric | Clear request | Ambiguous request |
| --- | ---: | ---: |
| Collected unique postings | 57 | 55 |
| Relevant postings | 37 | 50 |
| Identifiable employers | 36 | 45 |
| Successfully analysed postings | 37 | 50 |
| Extraction coverage | 100% | 100% |
| Clarification rounds | 0 | 1 |
| Jobs API calls | 7 | 7 |
| Search expansions | 1 | 1 |
| Postings within seven days | 10 | 17 |
| Valid posting date coverage | 67.57% | 56.00% |
| Comparable salary observations | 3 | 2 |
| Employer-disclosed salary coverage | 8.11% | 4.00% |
| Salary currency | INR | USD |
| Annual median midpoint | 800,000 | 222,252.50 |
| 25th percentile | 700,000 | 194,821.25 |
| 75th percentile | 1,400,000 | 249,683.75 |
| Overall confidence | Low | Low |
| Hiring outlook | Competitive | Hard to fill |
| Source URLs present | 37/37 | 50/50 |

The two runs produced 112 collected and 87 relevant postings in total
across the separate samples, with 87 accepted structured extractions and
14 jobs API calls. These totals exclude earlier development and failed runs.
Neither run reached the preferred raw collection target of 100; both exceeded
the minimum relevant evidence threshold within the request budget.

#### Leading technical skills

| Bangalore Data Analyst | Frequency | Austin Senior Software Engineer | Frequency |
| --- | ---: | --- | ---: |
| SQL | 70.27% | Java | 38.00% |
| Python | 54.05% | Python | 32.00% |
| Power BI | 45.95% | Kubernetes | 30.00% |
| Microsoft Excel | 35.14% | TypeScript | 30.00% |
| Tableau | 29.73% | AWS | 28.00% |

#### Recovery observed during live testing

An earlier ambiguous run failed to acquire postings because seniority was
repeated in the role and model-selected queries did not match the approved
plan. Intake normalisation and bounded selection retries with an approved
query fallback were added and regression-tested.

A subsequent run collected 38 postings, of which 32 were relevant, but
extraction exhausted retries during Gemini 503 and 429 errors. No skills
or salaries were invented. This incomplete report was superseded by the
successful final sample. The provider dashboard showed peak RPM of 16/15
and peak daily usage of 108/500 for the model over the displayed 28-day
period; this is not proof of daily quota exhaustion. Centralised LLM rate
limiting and backoff remain future work.

The final clear run recovered from temporary model errors. The final
ambiguous run recovered from rejected model-selected queries using the
approved-query fallback, corrected a pagination cursor, reused 33 cached
relevance decisions during expansion and recovered from transient model
errors. All 50 relevant postings were analysed. Four salary extractions
were rejected in the clear run and 18 in the ambiguous run.

#### Export verification

Both exported samples passed all eight local checks: Pydantic schema,
report evidence integrity, JSON/Markdown consistency, minimum relevant
threshold, API and expansion budgets, complete extraction coverage,
clarification history and mutually exclusive skill categories. All 87
supporting evidence records contained source URLs. URL presence does not
establish that the links are still accessible or that the source claims
have been independently verified.

#### Compensation and relevance audit

The accepted annual salary midpoints were:

| Market | Employer and role | Midpoint |
| --- | --- | ---: |
| Bangalore | BimaKavach, Data Analyst | INR 800,000 |
| Bangalore | Emergent Labs, Analytics Intern | INR 600,000 |
| Bangalore | TRANSFORMPLUS, Data Analyst + Capital Market Lead | INR 2,000,000 |
| Austin | Procore, Senior Software Engineer (Backend) | USD 167,390 |
| Austin | Procore, Senior Principal Software Engineer (Ruby) | USD 277,115 |

Median and quartile calculations match these exported observations.
The Bangalore sample spans intern and lead roles; the Austin salary sample
includes a principal role and comes from a single employer. This limits
role comparability and employer diversity. Original source-page salary
claims have not been independently checked. Both reports correctly withhold
numerical hiring-budget recommendations because compensation confidence
is Low. The Austin outlook reflects observed employer competition, not
measured candidate scarcity.

### 12.14 Current Evaluation Status

Completed: core workflow and application integration, bounded recovery,
relevance caching, numeric salary validation, skill normalisation regression,
27 cumulative offline suites, both required live samples and automated
verification of all four report files.

Remaining: broader labelled semantic evaluation, malicious-input evaluation,
independent source verification, systematic latency/token/cost benchmarking,
centralised model rate limiting, final repository audit and demonstration
recording. Final submission acceptance has not yet been claimed.


## 13. Known Evaluation Limitations

- Live job market data changes over time.
- Language model outputs may vary between executions.
- Small evaluation datasets may not represent all requests.
- The five-posting relevance test is insufficient to
  establish general classification accuracy.
- Extraction coverage does not measure semantic correctness.
- Mocked large-dataset tests do not establish live
  model accuracy at that scale.
- Skill relevance can depend on context.
- Skill normalisation aliases remain incomplete.
- Deterministic numeric salary validation has passed controlled tests,
  but semantic salary context and independent source-page accuracy have
  not been comprehensively evaluated.
- Salary samples include seniority variation and employer concentration.
- Salary disclosure bias limits compensation findings.
- Confidence thresholds are heuristic.
- Retrieved posting counts are not complete market totals.
- Job postings alone cannot validate candidate availability
  or actual time-to-hire.
- Operational latency, token usage and execution costs
  have not been systematically benchmarked.
- Passing controlled tests does not guarantee reliability
  across every real-world hiring request.

These limitations must remain visible in the final
technical documentation and submission evaluation.
