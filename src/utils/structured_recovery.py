
"""
Bounded recovery for structured LLM batch responses.

Preserves valid results and retries only unresolved items.
"""

from collections import Counter
from dataclasses import dataclass
from typing import Callable, Generic, TypeVar


InputType = TypeVar("InputType")
ResultType = TypeVar("ResultType")


@dataclass
class RecoveryResult(Generic[ResultType]):

    results: list[ResultType]
    missing_ids: list[str]
    warnings: list[str]
    attempts: int


def recover_batch(
    items: list[InputType],
    invoke: Callable[
        [list[InputType]],
        list[ResultType],
    ],
    input_id: Callable[[InputType], str],
    result_id: Callable[[ResultType], str],
    max_retries: int = 2,
) -> RecoveryResult[ResultType]:

    if max_retries < 0:
        raise ValueError(
            "max_retries cannot be negative."
        )

    expected = {
        input_id(item): item
        for item in items
    }

    if len(expected) != len(items):
        raise ValueError(
            "Input batch contains duplicate IDs."
        )

    accepted: dict[str, ResultType] = {}

    warnings: list[str] = []

    attempts = 0

    for attempt in range(max_retries + 1):

        pending = [
            item
            for item_id, item in expected.items()
            if item_id not in accepted
        ]

        if not pending:
            break

        pending_ids = {
            input_id(item)
            for item in pending
        }

        attempts += 1

        try:

            results = list(invoke(pending))

            response_ids = [
                result_id(result)
                for result in results
            ]

        except Exception as exc:

            warnings.append(
                f"Structured output attempt "
                f"{attempt + 1} failed for "
                f"{len(pending)} items "
                f"({type(exc).__name__})."
            )

            continue

        counts = Counter(response_ids)

        unknown_ids = set(response_ids) - pending_ids

        if unknown_ids:

            warnings.append(
                f"Ignored {len(unknown_ids)} "
                "unexpected structured output IDs."
            )

        duplicate_ids = {
            item_id
            for item_id, count in counts.items()
            if count > 1 and item_id in pending_ids
        }

        if duplicate_ids:

            warnings.append(
                f"Rejected {len(duplicate_ids)} "
                "duplicate structured output IDs."
            )

        for result in results:

            item_id = result_id(result)

            if item_id not in pending_ids:
                continue

            if item_id in duplicate_ids:
                continue

            accepted[item_id] = result

        remaining = len(expected) - len(accepted)

        if remaining:

            warnings.append(
                f"Structured output attempt "
                f"{attempt + 1}: "
                f"{remaining} unresolved items."
            )

    missing_ids = [
        item_id
        for item_id in expected
        if item_id not in accepted
    ]

    if missing_ids:

        warnings.append(
            f"Structured output recovery exhausted "
            f"after {attempts} attempts; "
            f"{len(missing_ids)} items remain unresolved."
        )

    ordered_results = [
        accepted[item_id]
        for item_id in expected
        if item_id in accepted
    ]

    return RecoveryResult(
        results=ordered_results,
        missing_ids=missing_ids,
        warnings=warnings,
        attempts=attempts,
    )
