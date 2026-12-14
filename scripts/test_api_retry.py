
from unittest.mock import Mock, patch

import httpx

from src.utils.api_retry import (
    execute_with_retry,
    ProviderResponseError,
)


SUCCESS = {
    "postings": [],
    "cursor": None,
    "warnings": [],
    "request_count": 1,
}


def http_error(status):

    request = httpx.Request(
        "GET",
        "https://example.com/search",
    )

    response = httpx.Response(
        status,
        request=request,
    )

    return httpx.HTTPStatusError(
        "Controlled HTTP failure",
        request=request,
        response=response,
    )


def main():

    with patch(
        "src.utils.api_retry.time.sleep"
    ) as sleep:

        invoke = Mock(return_value=SUCCESS)

        output = execute_with_retry(invoke, 10)

        assert output.data == SUCCESS
        assert output.attempts == 1
        assert output.failures == []

        sleep.assert_not_called()

        print("PASSED: Successful initial request")

        invoke = Mock(
            side_effect=[
                http_error(503),
                SUCCESS,
            ]
        )

        output = execute_with_retry(invoke, 10)

        assert output.data == SUCCESS
        assert output.attempts == 2
        assert output.failures[0]["http_status"] == 503

        print("PASSED: Transient HTTP failure recovered")

        invoke = Mock(
            side_effect=[
                httpx.ReadTimeout("Timeout"),
                SUCCESS,
            ]
        )

        output = execute_with_retry(invoke, 10)

        assert output.data == SUCCESS
        assert output.attempts == 2

        print("PASSED: Network timeout recovered")

        invoke = Mock(
            side_effect=[
                httpx.ConnectError("Connection failure"),
                SUCCESS,
            ]
        )

        output = execute_with_retry(invoke, 10)

        assert output.data == SUCCESS
        assert output.attempts == 2

        print("PASSED: Connection failure recovered")

        invoke = Mock(
            side_effect=[
                ProviderResponseError("Invalid JSON"),
                SUCCESS,
            ]
        )

        output = execute_with_retry(invoke, 10)

        assert output.data == SUCCESS
        assert output.attempts == 2

        print("PASSED: Malformed response recovered")

        sleep.reset_mock()

        invoke = Mock(
            side_effect=http_error(500)
        )

        output = execute_with_retry(
            invoke,
            remaining_budget=10,
            max_retries=2,
        )

        assert output.data is None
        assert output.attempts == 3
        assert invoke.call_count == 3

        assert [
            call.args[0]
            for call in sleep.call_args_list
        ] == [1.0, 2.0]

        print("PASSED: Retry limit enforced")
        print("PASSED: Exponential backoff")

        invoke = Mock(
            side_effect=http_error(503)
        )

        output = execute_with_retry(
            invoke,
            remaining_budget=2,
            max_retries=2,
        )

        assert output.attempts == 2
        assert invoke.call_count == 2

        print("PASSED: Remaining API budget enforced")

        invoke = Mock()

        output = execute_with_retry(
            invoke,
            remaining_budget=0,
        )

        assert output.attempts == 0

        invoke.assert_not_called()

        print("PASSED: Exhausted budget prevents requests")

        for status in (401, 403, 429):

            invoke = Mock(
                side_effect=http_error(status)
            )

            output = execute_with_retry(
                invoke,
                remaining_budget=10,
            )

            assert output.attempts == 1
            assert output.data is None
            assert output.stop_acquisition is True
            assert output.failures[0]["http_status"] == status

            print(f"PASSED: HTTP {status} stops acquisition")

        for status in (400, 404):

            invoke = Mock(
                side_effect=http_error(status)
            )

            output = execute_with_retry(invoke, 10)

            assert output.attempts == 1
            assert output.stop_acquisition is False

            print(f"PASSED: HTTP {status} not retried")

        invoke = Mock(
            side_effect=ValueError(
                "Invalid configuration"
            )
        )

        output = execute_with_retry(invoke, 10)

        assert output.attempts == 1

        print("PASSED: Permanent configuration failure")

        invoke = Mock(
            side_effect=http_error(503)
        )

        output = execute_with_retry(
            invoke,
            remaining_budget=10,
            max_retries=0,
        )

        assert output.attempts == 1

        print("PASSED: Zero-retry configuration")

    print("\nAll 16 API retry checks passed.")


if __name__ == "__main__":

    main()
