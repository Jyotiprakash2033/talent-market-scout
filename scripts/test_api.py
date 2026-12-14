
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.api.app import app


client = TestClient(app)


def main():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "ok"

    print("PASSED: Health endpoint")

    response = client.post(
        "/api/runs",
        json={"request": "   "},
    )

    assert response.status_code == 422

    print("PASSED: Empty request rejected")

    response = client.get(
        "/api/runs/unknown-thread"
    )

    assert response.status_code == 404

    print("PASSED: Unknown thread rejected")

    interrupted_result = {
        "__interrupt__": [
            SimpleNamespace(
                value={
                    "questions": [
                        "What type of engineer?",
                        "Which city in Texas?",
                    ],
                    "reason": "Ambiguous requirements.",
                    "round": 1,
                }
            )
        ],
        "warnings": [],
        "errors": [],
    }

    second_interrupt = {
        "__interrupt__": [
            SimpleNamespace(
                value={
                    "questions": [
                        "What seniority level?"
                    ],
                    "reason": "Further details required.",
                    "round": 2,
                }
            )
        ],
        "warnings": [],
        "errors": [],
    }

    failed_result = {
        "status": "failed",
        "errors": [
            "Controlled test failure."
        ],
    }

    with patch(
        "src.api.service.graph.invoke",
        side_effect=[
            interrupted_result,
            second_interrupt,
            failed_result,
        ],
    ) as mock_graph:

        response = client.post(
            "/api/runs",
            json={
                "request": "Engineer, Texas"
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert (
            data["status"]
            == "awaiting_clarification"
        )

        assert len(
            data["clarification"]["questions"]
        ) == 2

        thread_id = data["thread_id"]

        print("PASSED: Start execution")

        print("PASSED: Clarification response")

        response = client.get(
            f"/api/runs/{thread_id}"
        )

        assert response.status_code == 200

        assert (
            response.json()["thread_id"]
            == thread_id
        )

        print("PASSED: Session retrieval")

        response = client.post(
            f"/api/runs/{thread_id}/resume",
            json={
                "answer": "Software Engineer, Austin."
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["thread_id"] == thread_id

        assert (
            data["status"]
            == "awaiting_clarification"
        )

        assert (
            data["clarification"]["round"]
            == 2
        )

        print("PASSED: Native resume integration")

        calls = mock_graph.call_args_list

        assert (
            calls[0].kwargs["config"]
            == calls[1].kwargs["config"]
        )

        assert (
            calls[1].args[0].resume
            == "Software Engineer, Austin."
        )

        print("PASSED: Same-thread resumption")

        response = client.post(
            f"/api/runs/{thread_id}/resume",
            json={
                "answer": "Senior level."
            },
        )

        assert response.status_code == 200

        assert (
            response.json()["status"]
            == "failed"
        )

        print("PASSED: Agent failure propagation")

        response = client.post(
            f"/api/runs/{thread_id}/resume",
            json={
                "answer": "Try again."
            },
        )

        assert response.status_code == 409

        assert mock_graph.call_count == 3

        print("PASSED: Invalid resume prevented")

    print("\nAll API execution tests passed.")


if __name__ == "__main__":

    main()
