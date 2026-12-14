
from pprint import pprint

from src.nodes.intake import intake_node
from src.schemas import ClarificationExchange
from src.state import create_initial_state


def test_request(raw_request, history=None):
    print("\n" + "=" * 50)
    print("Input:", raw_request)

    state = create_initial_state(raw_request)

    if history:
        state["clarification_history"] = history

    result = intake_node(state)

    pprint(result)

    return result


# Test 1: Clear request
result = test_request("Data Analyst, Bangalore")

assert not result["needs_clarification"]


# Test 2: Ambiguous request
result = test_request("Engineer, Texas")

assert result["needs_clarification"]
assert 1 <= len(result["questions"]) <= 3


# Test 3: Missing location
result = test_request("Backend Developer")

assert result["needs_clarification"]


# Test 4: Request with clarification history
result = test_request(
    "Engineer, Texas",
    history=[
        ClarificationExchange(
            questions=[
                "What type of engineer?",
                "Which city in Texas?",
            ],
            answers="Software Engineer in Austin, Texas.",
        )
    ],
)

assert not result["needs_clarification"]


print("\nAll intake smoke tests passed.")
