
import json
from datetime import datetime, timedelta, timezone

from src.utils.api_retry import execute_with_retry
from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.llm import get_llm
from src.prompts.fetch import FETCH_SYSTEM_PROMPT
from src.schemas import JobPosting
from src.state import AgentState
from src.tools.jobs_api import search_jobs
from src.utils.deduplication import deduplicate_postings


def query_key(query) -> str:
    """Identify a provider search independently of local date filters."""

    return "|".join([
        query.title.casefold().strip(),
        query.location.casefold().strip(),
        query.country_code.lower(),
    ])



def fetch_node(state: AgentState) -> dict:
    """Collect job postings using controlled tool calling."""

    settings = get_settings()
    plan = state["search_plan"]

    postings = list(state.get("postings", []))
    calls = state.get("jobs_api_calls", 0)
    cursors = dict(state.get("search_cursors", {}))

    history = []
    warnings = []
    errors = []

    model = get_llm().bind_tools([search_jobs])

    round_number = state.get("search_retry_count", 0)

    total_budget = settings.max_jobs_api_calls_per_run

    total_rounds = settings.max_search_retries + 1

    round_budget = min(
        total_budget,
        (
            total_budget * (round_number + 1)
            + total_rounds - 1
        ) // total_rounds,
    )

    while (
        calls < round_budget
        and (
            len(postings) < plan.target_postings
            or (
                round_number > 0
                and len(state.get("relevant_postings", []))
                < settings.min_postings
            )
        )
    ):

        available = {}

        for query in plan.queries:

            key = query_key(query)

            if key in cursors and not cursors[key]:
                continue

            available[key] = query

        if not available:
            break

        options = [
            {
                "title": query.title,
                "location": query.location,
                "country_code": query.country_code,
                "cursor": cursors.get(key),
            }
            for key, query in available.items()
        ]

        context = {
            "available_queries": options,
            "postings_collected": len(postings),
            "target_postings": plan.target_postings,
            "remaining_api_calls": round_budget - calls,
        }

        selected_key = None
        selected_query = None
        args = {}

        # Recover malformed or unapproved model selections
        # without executing arbitrary search arguments.
        for attempt in range(
            settings.llm_max_retries + 1
        ):

            selection_context = dict(context)

            if attempt > 0:

                selection_context["correction"] = (
                    "The previous tool selection was invalid. "
                    "Copy title, location, country_code and "
                    "cursor exactly from one available query."
                )

            try:

                response = model.invoke([
                    SystemMessage(
                        content=FETCH_SYSTEM_PROMPT
                    ),
                    HumanMessage(
                        content=json.dumps(
                            selection_context
                        )
                    ),
                ])

                tool_calls = getattr(
                    response,
                    "tool_calls",
                    [],
                ) or []

                if (
                    len(tool_calls) != 1
                    or tool_calls[0].get("name")
                    != "search_jobs"
                ):

                    warnings.append(
                        f"Search selection attempt "
                        f"{attempt + 1}: invalid tool call."
                    )

                    continue

                candidate = tool_calls[0].get(
                    "args",
                    {},
                )

                if not isinstance(candidate, dict):

                    warnings.append(
                        "Invalid search argument format."
                    )

                    continue

                for key, query in available.items():

                    if (
                        str(candidate.get("title", ""))
                        .strip().casefold()
                        == query.title.strip().casefold()
                        and
                        str(candidate.get("location", ""))
                        .strip().casefold()
                        == query.location.strip().casefold()
                        and
                        str(candidate.get("country_code", ""))
                        .strip().lower()
                        == query.country_code.lower()
                    ):

                        selected_key = key
                        selected_query = query
                        args = candidate

                        break

                if selected_query is not None:
                    break

                warnings.append(
                    f"Search selection attempt "
                    f"{attempt + 1}: model selected a "
                    f"query outside the search plan."
                )

            except Exception as error:

                warnings.append(
                    f"Search selection attempt "
                    f"{attempt + 1} failed "
                    f"({type(error).__name__})."
                )

        # If model selection remains unsuccessful, execute
        # an approved query rather than abandon acquisition.
        if selected_query is None:

            selected_key, selected_query = next(
                iter(available.items())
            )

            args = {
                "title": selected_query.title,
                "location": selected_query.location,
                "country_code": selected_query.country_code,
                "cursor": cursors.get(selected_key),
            }

            warnings.append(
                "Search selection fallback used an "
                "approved query from the search plan."
            )

        expected_cursor = cursors.get(selected_key)

        if args.get("cursor") != expected_cursor:

            warnings.append(
                "Invalid pagination cursor was corrected."
            )

        safe_args = {
            "title": selected_query.title,
            "location": selected_query.location,
            "country_code": selected_query.country_code,
            "cursor": expected_cursor,
        }

        # Retry the same approved tool call within the
        # remaining search-round budget.
        outcome = execute_with_retry(
            invoke=lambda: search_jobs.invoke(safe_args),
            remaining_budget=round_budget - calls,
            max_retries=settings.api_max_retries,
        )

        # Count successful and failed invocation attempts.
        calls += outcome.attempts

        query_details = {
            "title": selected_query.title,
            "location": selected_query.location,
            "country_code": selected_query.country_code,
            "days": selected_query.days,
        }

        for failure in outcome.failures:

            history.append({
                **query_details,
                "status": "failed",
                **failure,
            })

        if outcome.data is None:

            last_failure = (
                outcome.failures[-1]
                if outcome.failures
                else {}
            )

            http_status = last_failure.get("http_status")

            if http_status is not None:

                errors.append(
                    f"Jobs API returned HTTP {http_status} "
                    f"after {outcome.attempts} attempt(s)."
                )

            else:

                errors.append(
                    "Jobs API request failed after "
                    f"{outcome.attempts} attempt(s): "
                    f"{last_failure.get('error', 'Unknown error')}."
                )

            if outcome.stop_acquisition:

                warnings.append(
                    "Job acquisition stopped because of an "
                    "authentication failure or rate limit."
                )

                break

            # Preserve the cursor if the round budget
            # prevented further transient retries.
            # A later expansion may retry this query.
            if (
                last_failure.get("retryable")
                and calls >= round_budget
                and outcome.attempts
                < settings.api_max_retries + 1
            ):

                warnings.append(
                    "Transient jobs API failure reached "
                    "the current search-round budget."
                )

                break

            cursors[selected_key] = None

            continue

        result = outcome.data

        if outcome.failures:

            warnings.append(
                "Jobs API request recovered after "
                f"{len(outcome.failures)} failed attempt(s)."
            )

        warnings.extend(
            result.get("warnings", [])
        )

        new_postings = []

        for item in result["postings"]:

            try:

                new_postings.append(
                    JobPosting.model_validate(item)
                )

            except (ValueError, TypeError):

                warnings.append(
                    "Malformed tool posting skipped."
                )

        cutoff = datetime.now(timezone.utc) - timedelta(
            days=selected_query.days
        )

        recent_postings = []

        for posting in new_postings:

            created = posting.created_at

            if created is not None:

                if created.tzinfo is None:

                    created = created.replace(
                        tzinfo=timezone.utc
                    )

                if created < cutoff:
                    continue

            recent_postings.append(posting)

        previous_count = len(postings)

        postings = deduplicate_postings(
            postings + recent_postings
        )

        new_cursor = result.get("cursor")

        if new_cursor == expected_cursor:
            new_cursor = None

        cursors[selected_key] = new_cursor

        history.append({
            **query_details,
            "retrieved": len(new_postings),
            "within_date_filter": len(recent_postings),
            "new_unique_postings": (
                len(postings) - previous_count
            ),
            "attempt": outcome.attempts,
            "status": "success",
        })

    if calls >= total_budget:

        warnings.append(
            "Jobs API request budget exhausted."
        )

    if len(postings) < plan.target_postings:

        warnings.append(
            f"Collected {len(postings)} unique postings "
            f"against a target of {plan.target_postings}."
        )

    return {
        "postings": postings,
        "jobs_api_calls": calls,
        "search_history": history,
        "search_cursors": cursors,
        "warnings": warnings,
        "errors": errors,
        "status": "processing",
    }
