
import json

from unittest.mock import Mock, patch

from src.config import get_settings

from src.nodes.filter import filter_node

from src.state import create_initial_state

from src.schemas import (
    HiringRequest,
    JobPosting,
    RelevanceResult,
    RelevanceBatch,
)


def make_posting(
    posting_id: str,
) -> JobPosting:

    return JobPosting(
        id=posting_id,
        title="Data Analyst",
        location="Bangalore",
        description="Python and SQL required.",
    )


def decision(
    posting_id: str,
    relevant: bool,
) -> RelevanceResult:

    return RelevanceResult(
        posting_id=posting_id,
        relevant=relevant,
        reason="Controlled test decision.",
    )


def make_state():

    state = create_initial_state(
        "Data Analyst, Bangalore"
    )

    state["request"] = HiringRequest(
        role="Data Analyst",
        location="Bangalore",
        country_code="in",
    )

    return state


def relevant_ids(output):

    return [
        posting.id
        for posting in output["relevant_postings"]
    ]


def submitted_ids(call):

    messages = call.args[0]

    payload = json.loads(
        messages[-1][1]
    )

    return [
        posting["posting_id"]
        for posting in payload["postings"]
    ]


def main():

    settings = get_settings()

    state = make_state()

    state["postings"] = [
        make_posting("a"),
        make_posting("b"),
    ]

    structured = Mock()

    fake_llm = Mock()

    fake_llm.with_structured_output.return_value = (
        structured
    )

    structured.invoke.side_effect = [
        RelevanceBatch(
            results=[
                decision("a", True),
                decision("b", False),
            ]
        ),
        RelevanceBatch(
            results=[
                decision("c", True),
            ]
        ),
        RelevanceBatch(
            results=[
                decision("d", False),
            ]
        ),
    ]

    with patch.object(
        settings,
        "batch_size",
        20,
    ), patch.object(
        settings,
        "llm_max_retries",
        2,
    ), patch(
        "src.nodes.filter.get_llm",
        return_value=fake_llm,
    ) as mocked_get_llm:

        # Initial classification.

        first = filter_node(state)

        assert relevant_ids(first) == ["a"]

        assert first["relevance_cache"] == {
            "a": True,
            "b": False,
        }

        assert state["relevance_cache"] == {}

        print("PASSED: Initial classification")

        print("PASSED: State not mutated directly")

        state.update(first)

        # First search expansion.

        state["postings"].append(
            make_posting("c")
        )

        second = filter_node(state)

        assert relevant_ids(second) == [
            "a", "c"
        ]

        assert submitted_ids(
            structured.invoke.call_args_list[1]
        ) == ["c"]

        print("PASSED: Only new postings evaluated")

        assert second["relevance_cache"]["a"] is True

        assert second["relevance_cache"]["b"] is False

        print("PASSED: Positive and negative decisions preserved")

        state.update(second)

        # Second search expansion.

        state["postings"].append(
            make_posting("d")
        )

        third = filter_node(state)

        assert relevant_ids(third) == [
            "a", "c"
        ]

        assert submitted_ids(
            structured.invoke.call_args_list[2]
        ) == ["d"]

        print("PASSED: Repeated expansion consistency")

        state.update(third)

        # All postings are already cached.

        call_count = (
            structured.invoke.call_count
        )

        llm_count = mocked_get_llm.call_count

        fourth = filter_node(state)

        assert relevant_ids(fourth) == [
            "a", "c"
        ]

        assert (
            structured.invoke.call_count
            == call_count
        )

        assert (
            mocked_get_llm.call_count
            == llm_count
        )

        print("PASSED: Fully cached execution avoids LLM calls")

    # Unresolved classification recovery.

    state = make_state()

    state["postings"] = [
        make_posting("x"),
        make_posting("y"),
    ]

    structured = Mock()

    fake_llm = Mock()

    fake_llm.with_structured_output.return_value = (
        structured
    )

    structured.invoke.side_effect = [
        RelevanceBatch(
            results=[
                decision("x", True),
            ]
        ),
        RelevanceBatch(results=[]),
        RelevanceBatch(results=[]),
    ]

    with patch.object(
        settings,
        "batch_size",
        20,
    ), patch.object(
        settings,
        "llm_max_retries",
        2,
    ), patch(
        "src.nodes.filter.get_llm",
        return_value=fake_llm,
    ):

        partial = filter_node(state)

    assert relevant_ids(partial) == ["x"]

    assert partial["relevance_cache"] == {
        "x": True
    }

    assert structured.invoke.call_count == 3

    print("PASSED: Unresolved posting not cached as irrelevant")

    assert len(partial["warnings"]) > 0

    print("PASSED: Recovery exhaustion recorded")

    state.update(partial)

    structured.invoke.reset_mock()

    structured.invoke.side_effect = None

    structured.invoke.return_value = RelevanceBatch(
        results=[
            decision("y", True),
        ]
    )

    with patch(
        "src.nodes.filter.get_llm",
        return_value=fake_llm,
    ):

        recovered = filter_node(state)

    assert relevant_ids(recovered) == [
        "x", "y"
    ]

    assert submitted_ids(
        structured.invoke.call_args_list[0]
    ) == ["y"]

    print("PASSED: Unresolved posting recovered later")

    # Independent execution state.

    independent = make_state()

    assert independent["relevance_cache"] == {}

    print("PASSED: Independent run cache initialization")

    # Empty collection.

    empty = make_state()

    with patch(
        "src.nodes.filter.get_llm"
    ) as mocked_llm:

        output = filter_node(empty)

        mocked_llm.assert_not_called()

    assert output["relevant_postings"] == []

    assert output["relevance_cache"] == {}

    print("PASSED: Empty posting collection handled")

    print(
        "\nAll 11 relevance cache checks passed."
    )


if __name__ == "__main__":

    main()
