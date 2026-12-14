
"""
Development-only API server for browser integration testing.

All job postings are synthetic.
No external LLM or jobs API requests are made.
"""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch
from threading import Lock
import time

import uvicorn

from langgraph.types import Command

from src.api.app import app
from src.state import create_initial_state

from src.schemas import (
    HiringRequest,
    JobPosting,
    PostingExtraction,
    ClarificationExchange,
)

from src.nodes.analyse import analyse_node
from src.nodes.report import report_node


sessions: dict[str, str] = {}
sessions_lock = Lock()


def build_completed_result(
    original_request: str,
    clarified: bool = False,
    answer: str = "",
) -> dict:

    state = create_initial_state(original_request)

    if clarified:

        role = "Software Engineer"
        location = "Austin, Texas"
        country_code = "us"
        currency = "USD"
        seniority = "Senior"

        technical_skills = [
            "Python",
            "JavaScript",
            "SQL",
            "Docker",
            "REST APIs",
            "Git",
        ]

        salary_base = 100000
        salary_increment = 2000

        state["clarification_history"] = [
            ClarificationExchange(
                questions=[
                    "What type of engineer are you hiring?",
                    "Which city in Texas?",
                    "What seniority level?",
                ],
                answers=answer,
            )
        ]

    else:

        role = "Data Analyst"
        location = "Bangalore"
        country_code = "in"
        currency = "INR"
        seniority = None

        technical_skills = [
            "SQL",
            "Python",
            "Excel",
            "Power BI",
            "Tableau",
            "Statistics",
        ]

        salary_base = 500000
        salary_increment = 15000

    state["request"] = HiringRequest(
        role=role,
        location=location,
        country_code=country_code,
        currency=currency,
        seniority=seniority,
    )

    now = datetime.now(timezone.utc)

    postings = []
    extractions = []

    for index in range(36):

        posting_id = f"synthetic-{index + 1:03d}"

        selected_skills = [
            skill
            for skill_index, skill in enumerate(
                technical_skills
            )
            if (index + skill_index) % (
                skill_index + 2
            ) != 0
        ]

        soft_skills = ["Communication"]

        if index % 2 == 0:
            soft_skills.append("Teamwork")

        if index % 3 == 0:
            soft_skills.append("Problem solving")

        has_salary = index % 3 != 0

        minimum = (
            salary_base + index * salary_increment
            if has_salary
            else None
        )

        maximum = (
            minimum * 1.3
            if minimum is not None
            else None
        )

        postings.append(
            JobPosting(
                id=posting_id,
                title=(
                    f"{seniority} {role}"
                    if seniority
                    else role
                ),
                company=(
                    f"Synthetic Employer "
                    f"{index % 12 + 1}"
                ),
                location=location,
                description=(
                    "Synthetic test posting. "
                    "Required skills: "
                    + ", ".join(
                        selected_skills + soft_skills
                    )
                ),
                salary_min=minimum,
                salary_max=maximum,
                currency=currency if has_salary else None,
                salary_period=(
                    "annual"
                    if has_salary
                    else "unknown"
                ),
                salary_is_predicted=(
                    False if has_salary else None
                ),
                created_at=(
                    now - timedelta(days=index % 25)
                ),
                source="synthetic_fixture",
                source_url=None,
            )
        )

        extractions.append(
            PostingExtraction(
                posting_id=posting_id,
                technical_skills=selected_skills,
                non_technical_skills=soft_skills,
            )
        )

    state["postings"] = postings

    state["relevant_postings"] = postings

    state["extracted_postings"] = extractions

    state["jobs_api_calls"] = 0

    state["search_retry_count"] = 0

    state["assumptions"] = [
        "This report uses synthetic test data.",
        "It must not be used for real hiring decisions.",
    ]

    state["warnings"] = [
        "Browser integration test: all postings are synthetic."
    ]

    state["search_history"] = [
        {
            "mode": "synthetic_fixture",
            "role": role,
            "location": location,
            "postings": len(postings),
            "external_api_calls": 0,
        }
    ]

    analysis_update = analyse_node(state)

    # Preserve existing entries in reducer-backed fields.
    for key, value in analysis_update.items():

        if key in {"warnings", "errors", "assumptions"}:

            state[key] = state.get(key, []) + value

        else:

            state[key] = value

    state.update(report_node(state))

    assert state["status"] == "completed"

    return state


def mock_invoke(graph_input, config=None):

    thread_id = config["configurable"]["thread_id"]

    # Brief delay to exercise the loading interface.
    time.sleep(1.5)

    if isinstance(graph_input, Command):

        with sessions_lock:
            original_request = sessions.pop(thread_id)

        return build_completed_result(
            original_request,
            clarified=True,
            answer=str(graph_input.resume),
        )

    original_request = graph_input["raw_request"]

    normalized = original_request.strip().lower()

    if normalized == "test failure":

        return {
            "status": "failed",
            "errors": [
                "Synthetic integration test failure."
            ],
            "warnings": [],
        }

    if normalized == "engineer, texas":

        with sessions_lock:
            sessions[thread_id] = original_request

        return {
            "__interrupt__": [
                SimpleNamespace(
                    value={
                        "type": "clarification",
                        "questions": [
                            "What type of engineer are you hiring?",
                            "Which city in Texas?",
                            "What seniority level?",
                        ],
                        "reason": (
                            "The engineering discipline, "
                            "city and seniority are unspecified."
                        ),
                        "round": 1,
                    }
                )
            ],
            "warnings": [
                "Synthetic integration test mode."
            ],
            "errors": [],
        }

    return build_completed_result(original_request)


if __name__ == "__main__":

    print("=" * 60)
    print("SYNTHETIC BROWSER INTEGRATION TEST SERVER")
    print("No external API calls will be made.")
    print("Reports are not real market research.")
    print("=" * 60)

    with patch(
        "src.api.service.graph.invoke",
        side_effect=mock_invoke,
    ):

        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
        )
