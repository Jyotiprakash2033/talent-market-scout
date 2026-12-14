
from unittest.mock import Mock, patch

from src.config import get_settings
from src.state import create_initial_state

from src.nodes.intake import (
    validate_requirements,
    clean_questions,
    intake_node,
)

from src.schemas import (
    HiringRequest,
    ClarificationResult,
)


def make_request(**overrides):

    values = {
        "role": "Data Analyst",
        "location": "Bangalore",
        "country_code": "in",
    }

    values.update(overrides)

    return HiringRequest(**values)


def run_intake(responses):

    settings = get_settings()

    state = create_initial_state(
        "Engineer, Texas"
    )

    structured_model = Mock()

    structured_model.invoke.side_effect = responses

    model = Mock()

    model.with_structured_output.return_value = (
        structured_model
    )

    with (
        patch.object(
            settings,
            "llm_max_retries",
            2,
        ),
        patch(
            "src.nodes.intake.get_llm",
            return_value=model,
        ),
    ):

        output = intake_node(state)

    return (
        output,
        structured_model.invoke.call_count,
    )


def main():

    # 1. Clear hiring request.

    request, questions = validate_requirements(
        make_request()
    )

    assert request.role == "Data Analyst"

    assert request.location == "Bangalore"

    assert request.country_code == "in"

    assert questions == []

    print("PASSED: Clear hiring request")

    # 2. Generic role requires specialization.

    request, questions = validate_requirements(
        make_request(
            role="Engineer",
            location="Texas",
            country_code="us",
        )
    )

    assert questions

    assert any(
        "engineer" in question.lower()
        for question in questions
    )

    print("PASSED: Generic role requires clarification")

    # 3. State-wide geographical market.

    request, questions = validate_requirements(
        make_request(
            role="Software Engineer",
            location="Texas",
            country_code="us",
        )
    )

    assert request.location == "Texas"

    assert questions == []

    print("PASSED: State-wide market accepted")

    # 4. Ambiguous geographical market.

    request, questions = validate_requirements(
        make_request(
            location="Anywhere",
        )
    )

    assert questions

    assert any(
        "search cover" in question.lower()
        for question in questions
    )

    print("PASSED: Ambiguous market rejected")

    # 5. Missing location.

    request, questions = validate_requirements(
        make_request(
            location=None,
        )
    )

    assert questions

    assert request.location is None

    print("PASSED: Missing location detected")

    # 6. Invalid country code.

    request, questions = validate_requirements(
        make_request(
            country_code="invalid",
        )
    )

    assert request.country_code is None

    assert any(
        "country" in question.lower()
        for question in questions
    )

    print("PASSED: Invalid country code detected")

    # 7. Blank clarification questions.

    questions = clean_questions([
        "",
        "   ",
        "Which role?",
    ])

    assert questions == [
        "Which role?"
    ]

    print("PASSED: Blank questions removed")

    # 8. Duplicate clarification questions.

    questions = clean_questions([
        "Which role?",
        "which role?",
        " Which role? ",
    ])

    assert len(questions) == 1

    print("PASSED: Duplicate questions removed")

    # 9. Essential fallback questions take priority.

    ambiguous_request = make_request(
        role="Engineer",
        location="Texas",
        country_code="us",
    )

    response = ClarificationResult(
        request=ambiguous_request,
        needs_clarification=True,
        questions=[
            "What job role are you looking to hire for?",
            "What type of engineer are you looking to hire?",
            "Which seniority level is preferred?",
        ],
        reason="The engineering specialization is unclear.",
    )

    output, calls = run_intake([
        response
    ])

    assert calls == 1

    assert output["needs_clarification"] is True

    _, expected_questions = validate_requirements(
        ambiguous_request
    )

    assert output["questions"] == expected_questions

    assert len(output["questions"]) == 1

    assert "engineer" in (
        output["questions"][0].lower()
    )

    print("PASSED: Essential fallback questions retained")

    # 10. Multiple missing requirements are preserved.

    incomplete_request = make_request(
        role=None,
        location=None,
        country_code=None,
    )

    response = ClarificationResult(
        request=incomplete_request,
        needs_clarification=True,
        questions=[
            "Could you provide more details?"
        ],
        reason="Role and location are missing.",
    )

    output, calls = run_intake([
        response
    ])

    assert calls == 1

    assert output["needs_clarification"] is True

    _, expected_questions = validate_requirements(
        incomplete_request
    )

    assert output["questions"] == expected_questions

    assert len(output["questions"]) == 2

    assert any(
        "role" in question.lower()
        for question in output["questions"]
    )

    assert any(
        "search cover" in question.lower()
        for question in output["questions"]
    )

    print("PASSED: Multiple essential requirements retained")

    # 11. Model questions remain available when
    # deterministic validation detects no missing fields.

    response = ClarificationResult(
        request=make_request(),
        needs_clarification=True,
        questions=[
            "Which of the conflicting hiring requirements is correct?"
        ],
        reason="The request contains conflicting requirements.",
    )

    output, calls = run_intake([
        response
    ])

    assert calls == 1

    assert output["needs_clarification"] is True

    assert output["questions"] == response.questions

    print("PASSED: Model-detected ambiguity preserved")

    # 12. Malformed structured response recovery.

    valid_response = ClarificationResult(
        request=make_request(
            role="Software Engineer",
            location="Austin, Texas",
            country_code="us",
        ),
        needs_clarification=False,
        questions=[],
        reason="The request is sufficiently specific.",
    )

    output, calls = run_intake([
        {"invalid": "response"},
        valid_response,
    ])

    assert calls == 2

    assert output["needs_clarification"] is False

    assert output["request"].role == "Software Engineer"

    assert output["questions"] == []

    assert output["warnings"]

    print("PASSED: Malformed intake response recovered")

    # 13. Exhausted recovery attempts.

    output, calls = run_intake([
        RuntimeError("Controlled failure"),
        RuntimeError("Controlled failure"),
        RuntimeError("Controlled failure"),
    ])

    assert calls == 3

    assert output["needs_clarification"] is True

    assert output["questions"]

    assert len(output["warnings"]) == 3

    assert output["status"] == "processing"

    print("PASSED: Intake recovery exhaustion handled")

    print("\nAll 13 intake reliability checks passed.")


if __name__ == "__main__":

    main()
