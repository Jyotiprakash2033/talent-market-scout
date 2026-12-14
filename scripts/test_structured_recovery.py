
from unittest.mock import Mock

from src.utils.structured_recovery import (
    recover_batch,
)


def execute(
    items,
    invoke,
    retries=2,
):

    return recover_batch(
        items=items,
        invoke=invoke,
        input_id=lambda item: item,
        result_id=lambda result: result["id"],
        max_retries=retries,
    )


def result(item_id):

    return {
        "id": item_id,
        "value": f"Result {item_id}",
    }


def main():

    items = ["a", "b", "c"]

    # Test 1: Complete first response.

    invoke = Mock(
        return_value=[
            result("a"),
            result("b"),
            result("c"),
        ]
    )

    recovered = execute(items, invoke)

    assert len(recovered.results) == 3
    assert recovered.attempts == 1
    assert recovered.missing_ids == []
    assert invoke.call_count == 1

    print("PASSED: Complete first response")

    # Test 2: Retry only missing items.

    invoke = Mock(
        side_effect=[
            [result("a"), result("b")],
            [result("c")],
        ]
    )

    recovered = execute(items, invoke)

    assert len(recovered.results) == 3
    assert recovered.missing_ids == []
    assert recovered.attempts == 2

    assert invoke.call_args_list[0].args[0] == [
        "a", "b", "c"
    ]

    assert invoke.call_args_list[1].args[0] == [
        "c"
    ]

    print("PASSED: Selective missing-item retry")

    # Test 3: Recover from structured output failure.

    invoke = Mock(
        side_effect=[
            ValueError("Malformed output"),
            [
                result("a"),
                result("b"),
                result("c"),
            ],
        ]
    )

    recovered = execute(items, invoke)

    assert len(recovered.results) == 3
    assert recovered.attempts == 2
    assert len(recovered.warnings) > 0

    print("PASSED: Structured output exception recovery")

    # Test 4: Ignore unknown IDs.

    invoke = Mock(
        side_effect=[
            [
                result("a"),
                result("unknown"),
            ],
            [
                result("b"),
                result("c"),
            ],
        ]
    )

    recovered = execute(items, invoke)

    assert len(recovered.results) == 3

    assert {
        item["id"]
        for item in recovered.results
    } == set(items)

    print("PASSED: Unknown IDs rejected")

    # Test 5: Reject ambiguous duplicate results.

    invoke = Mock(
        side_effect=[
            [
                result("a"),
                result("a"),
                result("b"),
            ],
            [
                result("a"),
                result("c"),
            ],
        ]
    )

    recovered = execute(items, invoke)

    assert len(recovered.results) == 3

    assert invoke.call_args_list[1].args[0] == [
        "a", "c"
    ]

    print("PASSED: Duplicate IDs recovered")

    # Test 6: Preserve partial results after exhaustion.

    invoke = Mock(
        side_effect=[
            [result("a")],
            RuntimeError("Temporary error"),
            [],
        ]
    )

    recovered = execute(items, invoke)

    assert recovered.attempts == 3
    assert len(recovered.results) == 1
    assert recovered.results[0]["id"] == "a"
    assert recovered.missing_ids == ["b", "c"]

    print("PASSED: Partial results preserved")

    # Test 7: Enforce retry limit.

    invoke = Mock(
        side_effect=RuntimeError(
            "Persistent failure"
        )
    )

    recovered = execute(
        items,
        invoke,
        retries=2,
    )

    assert invoke.call_count == 3
    assert recovered.attempts == 3
    assert recovered.results == []
    assert recovered.missing_ids == items

    print("PASSED: Retry limit enforced")

    # Test 8: Zero retries.

    invoke = Mock(
        return_value=[result("a")]
    )

    recovered = execute(
        items,
        invoke,
        retries=0,
    )

    assert invoke.call_count == 1
    assert recovered.missing_ids == ["b", "c"]

    print("PASSED: Zero-retry configuration")

    # Test 9: Preserve input ordering.

    invoke = Mock(
        side_effect=[
            [result("c")],
            [result("b"), result("a")],
        ]
    )

    recovered = execute(items, invoke)

    assert [
        item["id"]
        for item in recovered.results
    ] == items

    print("PASSED: Deterministic result ordering")

    # Test 10: Empty input.

    invoke = Mock()

    recovered = execute([], invoke)

    assert recovered.results == []
    assert recovered.missing_ids == []
    assert recovered.attempts == 0

    invoke.assert_not_called()

    print("PASSED: Empty batch handled")

    # Test 11: Do not overwrite accepted results.

    invoke = Mock(
        side_effect=[
            [result("a")],
            [
                {"id": "a", "value": "Changed"},
                result("b"),
                result("c"),
            ],
        ]
    )

    recovered = execute(items, invoke)

    assert recovered.results[0] == result("a")

    print("PASSED: Accepted results cannot be overwritten")

    # Test 12: Reject duplicate input IDs.

    invoke = Mock()

    try:

        execute(["a", "a"], invoke)

    except ValueError:

        pass

    else:

        raise AssertionError(
            "Duplicate input IDs were accepted."
        )

    invoke.assert_not_called()

    print("PASSED: Duplicate input IDs rejected")

    print(
        "\nAll 12 structured recovery checks passed."
    )


if __name__ == "__main__":

    main()
