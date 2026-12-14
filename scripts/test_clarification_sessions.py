
from threading import Lock
from unittest.mock import Mock, patch

from src.api.service import (
    AgentService,
    RunConflictError,
    RunNotFoundError,
)

from src.config import get_settings
from src.graph import graph

from src.schemas import (
    ClarificationResult,
    HiringRequest,
)


def ambiguous_response():

    return ClarificationResult(
        request=HiringRequest(
            role="Engineer",
            location="Texas",
            country_code="us",
        ),
        needs_clarification=True,
        questions=[
            "What type of engineer are you hiring?"
        ],
        reason="Engineering specialization missing.",
    )


def config(thread_id):

    return {
        "configurable": {
            "thread_id": thread_id,
        }
    }


def expect_conflict(action):

    try:

        action()

    except RunConflictError:

        return

    raise AssertionError(
        "Expected RunConflictError."
    )


def main():

    service = AgentService()

    settings = get_settings()

    structured = Mock()

    structured.invoke.return_value = (
        ambiguous_response()
    )

    llm = Mock()

    llm.with_structured_output.return_value = (
        structured
    )

    with patch.object(
        settings,
        "max_clarification_rounds",
        3,
    ), patch(
        "src.nodes.intake.get_llm",
        return_value=llm,
    ):

        first = service.start_run(
            "Engineer, Texas"
        )

        second = service.start_run(
            "Engineer, Texas"
        )

        assert first.status == (
            "awaiting_clarification"
        )

        assert second.status == (
            "awaiting_clarification"
        )

        assert first.thread_id != second.thread_id

        print("PASSED: Independent execution thread IDs")

        assert first.clarification.round == 1

        print("PASSED: Actual LangGraph interruption")

        first_id = first.thread_id

        second_id = second.thread_id

        state = graph.get_state(
            config(first_id)
        ).values

        assert state["clarification_rounds"] == 0

        print("PASSED: Initial checkpoint available")

        resumed = service.resume_run(
            first_id,
            "I don't know",
        )

        assert resumed.thread_id == first_id

        assert resumed.status == (
            "awaiting_clarification"
        )

        assert resumed.clarification.round == 2

        print("PASSED: Native same-thread resumption")

        state = graph.get_state(
            config(first_id)
        ).values

        assert state["clarification_rounds"] == 1

        assert len(
            state["clarification_history"]
        ) == 1

        assert (
            state["clarification_history"][0].answers
            == "I don't know"
        )

        print("PASSED: Clarification history persisted")

        other_state = graph.get_state(
            config(second_id)
        ).values

        assert (
            other_state["clarification_rounds"] == 0
        )

        assert (
            other_state["clarification_history"] == []
        )

        assert (
            other_state["relevance_cache"] == {}
        )

        print("PASSED: Checkpoint state isolation")

        # Deterministically simulate a request already
        # holding the per-thread execution lock.
        lock = service._get_lock(first_id)

        lock.acquire()

        try:

            expect_conflict(
                lambda: service.resume_run(
                    first_id,
                    "Another answer",
                )
            )

        finally:

            lock.release()

        print("PASSED: Concurrent resume prevented")

        third = service.resume_run(
            first_id,
            "Anything",
        )

        assert third.status == (
            "awaiting_clarification"
        )

        assert third.clarification.round == 3

        print("PASSED: Repeated vague response bounded")

        failed = service.resume_run(
            first_id,
            "Whatever",
        )

        assert failed.status == "failed"

        assert failed.errors

        final_state = graph.get_state(
            config(first_id)
        ).values

        assert (
            final_state["clarification_rounds"] == 3
        )

        assert len(
            final_state["clarification_history"]
        ) == 3

        assert final_state["jobs_api_calls"] == 0

        print("PASSED: Clarification limit enforced")

        print("PASSED: Unresolved request never starts acquisition")

        expect_conflict(
            lambda: service.resume_run(
                first_id,
                "Software Engineer",
            )
        )

        print("PASSED: Failed session cannot be resumed")

        unchanged = service.get_run(
            second_id
        )

        assert unchanged.status == (
            "awaiting_clarification"
        )

        assert unchanged.clarification.round == 1

        print("PASSED: Other session remains unaffected")

        try:

            service.get_run(
                "unknown-thread-id"
            )

        except RunNotFoundError:

            pass

        else:

            raise AssertionError(
                "Unknown thread was accepted."
            )

        print("PASSED: Unknown session rejected")

        # Verify that the real clarification history
        # is supplied to the intake model.
        import json

        resume_payload = json.loads(
            structured.invoke.call_args_list[2]
            .args[0][-1].content
        )

        assert (
            resume_payload["clarification_history"][0]
            ["answers"] == "I don't know"
        )

        print("PASSED: Intake receives clarification history")

    print(
        "\nAll 14 clarification session checks passed."
    )


if __name__ == "__main__":

    main()
