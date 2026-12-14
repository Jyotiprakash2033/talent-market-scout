
"""
Budget-aware retries for transient jobs API failures.
"""

import time

from dataclasses import dataclass, field
from typing import Callable

import httpx


RETRYABLE_HTTP_STATUSES = {
    408, 500, 502, 503, 504
}

STOP_HTTP_STATUSES = {
    401, 403, 429
}


class ProviderResponseError(ValueError):
    """Provider returned an invalid response."""


@dataclass
class APIResult:

    data: dict | None = None
    attempts: int = 0
    failures: list[dict] = field(default_factory=list)
    stop_acquisition: bool = False


def execute_with_retry(
    invoke: Callable[[], dict],
    remaining_budget: int,
    max_retries: int = 2,
    base_delay: float = 1.0,
) -> APIResult:

    if max_retries < 0:
        raise ValueError("Invalid retry limit")

    if base_delay < 0:
        raise ValueError("Invalid retry delay")

    outcome = APIResult()

    max_attempts = min(
        max(remaining_budget, 0),
        max_retries + 1,
    )

    for attempt in range(max_attempts):

        outcome.attempts += 1

        status = None
        retryable = False

        try:

            outcome.data = invoke()

            return outcome

        except httpx.HTTPStatusError as error:

            status = error.response.status_code

            retryable = (
                status in RETRYABLE_HTTP_STATUSES
            )

            outcome.stop_acquisition = (
                status in STOP_HTTP_STATUSES
            )

            error_type = "HTTPStatusError"

        except (
            httpx.TransportError,
            ProviderResponseError,
        ) as error:

            retryable = True
            error_type = type(error).__name__

        except Exception as error:

            retryable = False
            error_type = type(error).__name__

        failure = {
            "attempt": outcome.attempts,
            "error": error_type,
            "retryable": retryable,
        }

        if status is not None:
            failure["http_status"] = status

        outcome.failures.append(failure)

        if outcome.stop_acquisition:
            break

        if not retryable:
            break

        if attempt + 1 >= max_attempts:
            break

        # Exponential backoff, capped at 8 seconds.
        delay = min(
            base_delay * (2 ** attempt),
            8.0,
        )

        time.sleep(delay)

    return outcome
