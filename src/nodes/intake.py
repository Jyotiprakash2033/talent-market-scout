
import json

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)

from src.config import get_settings
from src.llm import get_llm
from src.prompts.intake import INTAKE_SYSTEM_PROMPT

from src.schemas import (
    ClarificationResult,
    HiringRequest,
)

from src.state import AgentState


GENERIC_ROLES = {
    "engineer",
    "developer",
    "analyst",
    "manager",
    "consultant",
    "specialist",
    "associate",
    "professional",
    "employee",
    "worker",
    "any",
    "anything",
    "unknown",
    "unspecified",
    "not specified",
    "none",
    "n/a",
}


AMBIGUOUS_LOCATIONS = {
    "any",
    "anywhere",
    "everywhere",
    "worldwide",
    "global",
    "remote",
    "unknown",
    "unspecified",
    "not specified",
    "none",
    "n/a",
}


def normalize_text(value: str | None) -> str:

    return " ".join(
        (value or "").split()
    )


def clean_questions(
    questions: list[str],
) -> list[str]:

    cleaned = []
    seen = set()

    for question in questions:

        question = normalize_text(question)

        if not question:
            continue

        key = question.rstrip("?.!").casefold()

        if key in seen:
            continue

        seen.add(key)

        cleaned.append(question)

    return cleaned[:3]


def validate_requirements(
    request: HiringRequest,
) -> tuple[HiringRequest, list[str]]:

    request = request.model_copy(
        deep=True
    )

    request.role = (
        normalize_text(request.role) or None
    )

    request.location = (
        normalize_text(request.location) or None
    )

    # Keep seniority separate from the actual job role.
    request.seniority = (
        normalize_text(request.seniority) or None
    )

    if request.role and request.seniority:

        prefix = request.seniority + " "

        while request.role.casefold().startswith(
            prefix.casefold()
        ):
            request.role = request.role[len(prefix):].strip()

        request.role = request.role or None

    country_code = normalize_text(
        request.country_code
    ).lower()

    questions = []

    role_key = (
        request.role or ""
    ).casefold()

    location_key = (
        request.location or ""
    ).casefold()

    if not role_key:

        questions.append(
            "What job role are you looking to hire for?"
        )

    elif role_key in GENERIC_ROLES:

        questions.append(
            f"What type of {request.role.lower()} "
            "are you looking to hire?"
        )

    if (
        not location_key
        or location_key in AMBIGUOUS_LOCATIONS
    ):

        questions.append(
            "Which city, region or country "
            "should the search cover?"
        )

    valid_country = (
        len(country_code) == 2
        and country_code.isascii()
        and country_code.isalpha()
        and country_code not in {"xx", "zz"}
    )

    if valid_country:

        request.country_code = country_code

    else:

        request.country_code = None

        if (
            location_key
            and location_key
            not in AMBIGUOUS_LOCATIONS
        ):

            questions.append(
                "Which country should the search cover?"
            )

    return request, questions


def intake_node(
    state: AgentState,
) -> dict:

    settings = get_settings()

    clarification_history = [
        exchange.model_dump(mode="json")
        for exchange in state.get(
            "clarification_history",
            [],
        )
    ]

    context = {
        "original_request": state["raw_request"],
        "clarification_history": clarification_history,
    }

    messages = [
        SystemMessage(
            content=INTAKE_SYSTEM_PROMPT
        ),
        HumanMessage(
            content=json.dumps(
                context,
                ensure_ascii=False,
            )
        ),
    ]

    warnings = []

    result = None

    try:

        structured_llm = (
            get_llm().with_structured_output(
                ClarificationResult
            )
        )

    except Exception as error:

        raise RuntimeError(
            "Unable to initialize intake model."
        ) from error

    for attempt in range(
        settings.llm_max_retries + 1
    ):

        try:

            response = structured_llm.invoke(
                messages
            )

            result = (
                ClarificationResult.model_validate(
                    response
                )
            )

            break

        except Exception as error:

            warnings.append(
                f"Intake attempt {attempt + 1} failed "
                f"({type(error).__name__})."
            )

    if result is None:

        return {
            "needs_clarification": True,
            "clarification_reason": (
                "The hiring request could not be "
                "interpreted reliably."
            ),
            "questions": [
                "Could you restate the specific job role "
                "and geographical hiring market?"
            ],
            "warnings": warnings,
            "status": "processing",
        }

    request, fallback_questions = (
        validate_requirements(
            result.request
        )
    )

    model_questions = clean_questions(
        result.questions
    )

    # Keep targeted model questions while ensuring
    # independently detected missing requirements
    # are not silently ignored.
    # Deterministic questions take priority when
    # essential hiring requirements are missing.
    questions = clean_questions(
        fallback_questions or model_questions
    )

    needs_clarification = (
        result.needs_clarification
        or bool(fallback_questions)
        or bool(model_questions)
    )

    if needs_clarification and not questions:

        questions = [
            "Could you provide more specific "
            "hiring requirements?"
        ]

    existing_assumptions = set(
        state.get("assumptions", [])
    )

    assumptions = []

    # Do not persist tentative assumptions while
    # essential requirements remain unresolved.
    if not needs_clarification:

        for assumption in result.assumptions:

            assumption = normalize_text(
                assumption
            )

            if (
                assumption
                and assumption not in existing_assumptions
            ):

                assumptions.append(assumption)

                existing_assumptions.add(assumption)

    reason = normalize_text(
        result.reason
    )

    if needs_clarification and not reason:

        reason = (
            "Essential hiring requirements "
            "remain unresolved."
        )

    return {
        "request": request,
        "needs_clarification": needs_clarification,
        "clarification_reason": reason,
        "questions": (
            questions
            if needs_clarification
            else []
        ),
        "assumptions": assumptions,
        "warnings": warnings,
        "status": "processing",
    }
