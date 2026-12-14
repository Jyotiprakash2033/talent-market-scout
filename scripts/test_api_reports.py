
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.api.app import app

from src.state import create_initial_state

from src.schemas import (
    HiringRequest,
    MarketReport,
    JobPosting,
    PostingExtraction,
)

from src.nodes.analyse import analyse_node
from src.nodes.report import report_node


client = TestClient(app)


def build_test_result() -> dict:

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["request"] = HiringRequest(
        role="Data Analyst",
        location="Bangalore",
        country_code="in",
        currency="INR",
    )

    postings = [
        JobPosting(
            id="api-test-001",
            title="Data Analyst",
            company="Example Analytics",
            location="Bangalore",
            description="Python and SQL required.",
            source="fixture",
        )
    ]

    state["postings"] = postings

    state["relevant_postings"] = postings

    state["extracted_postings"] = [
        PostingExtraction(
            posting_id="api-test-001",
            technical_skills=[
                "Python",
                "SQL",
            ],
        )
    ]

    state.update(
        analyse_node(state)
    )

    state.update(
        report_node(state)
    )

    assert state["status"] == "completed"

    assert isinstance(
        state["report"],
        MarketReport,
    )

    return state


def main():

    completed_result = build_test_result()

    expected_report = completed_result["report"]

    with patch(
        "src.api.service.graph.invoke",
        return_value=completed_result,
    ) as mock_graph:

        response = client.post(
            "/api/runs",
            json={
                "request": "Data Analyst, Bangalore"
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["status"] == "completed"

        assert data["report"] is not None

        thread_id = data["thread_id"]

        print("PASSED: Completed execution response")

        response = client.get(
            f"/api/runs/{thread_id}/report"
        )

        assert response.status_code == 200

        restored_report = (
            MarketReport.model_validate(
                response.json()
            )
        )

        assert restored_report == expected_report

        print("PASSED: Structured report retrieval")

        response = client.get(
            f"/api/runs/{thread_id}/download",
            params={"format": "json"},
        )

        assert response.status_code == 200

        assert "application/json" in (
            response.headers["content-type"]
        )

        assert "market-report.json" in (
            response.headers["content-disposition"]
        )

        restored_report = (
            MarketReport.model_validate_json(
                response.text
            )
        )

        assert restored_report == expected_report

        print("PASSED: JSON report download")

        response = client.get(
            f"/api/runs/{thread_id}/download",
            params={"format": "markdown"},
        )

        assert response.status_code == 200

        assert "text/markdown" in (
            response.headers["content-type"]
        )

        assert "market-report.md" in (
            response.headers["content-disposition"]
        )

        assert "## 1. Brief Summary" in response.text

        assert "## 4. Hiring Outlook" in response.text

        assert "## 6. Run Notes" in response.text

        assert "## 7. Supporting Evidence" in response.text

        print("PASSED: Markdown report download")

        response = client.get(
            f"/api/runs/{thread_id}/download"
        )

        assert response.status_code == 200

        assert "application/json" in (
            response.headers["content-type"]
        )

        print("PASSED: Default download format")

        response = client.get(
            f"/api/runs/{thread_id}/download",
            params={"format": "pdf"},
        )

        assert response.status_code == 422

        print("PASSED: Invalid format rejected")

        assert mock_graph.call_count == 1

        print("PASSED: Downloads do not rerun agent")

    response = client.get(
        "/api/runs/unknown-thread/report"
    )

    assert response.status_code == 404

    print("PASSED: Unknown report rejected")

    response = client.get(
        "/api/runs/unknown-thread/download"
    )

    assert response.status_code == 404

    print("PASSED: Unknown download rejected")

    interrupted_result = {
        "__interrupt__": [
            SimpleNamespace(
                value={
                    "questions": [
                        "What type of engineer?"
                    ],
                    "reason": "Ambiguous role.",
                    "round": 1,
                }
            )
        ],
        "warnings": [],
        "errors": [],
    }

    with patch(
        "src.api.service.graph.invoke",
        return_value=interrupted_result,
    ):

        response = client.post(
            "/api/runs",
            json={
                "request": "Engineer, Texas"
            },
        )

        thread_id = response.json()["thread_id"]

        response = client.get(
            f"/api/runs/{thread_id}/report"
        )

        assert response.status_code == 409

        response = client.get(
            f"/api/runs/{thread_id}/download"
        )

        assert response.status_code == 409

        print("PASSED: Incomplete report protected")

    with patch(
        "src.api.service.graph.invoke",
        side_effect=RuntimeError(
            "Controlled execution exception"
        ),
    ):

        response = client.post(
            "/api/runs",
            json={
                "request": "Data Analyst, Bangalore"
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["status"] == "failed"

        assert data["report"] is None

        assert "Controlled execution exception" not in (
            response.text
        )

        response = client.get(
            f"/api/runs/{data['thread_id']}/report"
        )

        assert response.status_code == 409

        print("PASSED: Unexpected execution failure handled")

    print("\nAll report API tests passed.")


if __name__ == "__main__":

    main()
