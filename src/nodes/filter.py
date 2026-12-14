
import json

from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.llm import get_llm
from src.prompts.filter import RELEVANCE_SYSTEM_PROMPT
from src.schemas import RelevanceBatch
from src.state import AgentState


def filter_node(state: AgentState) -> dict:
    """Filter collected postings against hiring requirements."""

    settings = get_settings()

    request = state["request"]
    postings = state.get("postings", [])

    relevant = []
    warnings = []
    errors = []

    if not postings:
        return {
            "relevant_postings": [],
            "warnings": ["No postings available for relevance filtering."],
        }

    model = get_llm().with_structured_output(
        RelevanceBatch
    )

    batch_size = settings.batch_size

    for start in range(0, len(postings), batch_size):

        batch = postings[start:start + batch_size]

        context = {
            "hiring_request": request.model_dump(mode="json"),
            "postings": [
                {
                    "posting_id": job.id,
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "employment_type": job.employment_type,
                    "description": job.description[:4000],
                }
                for job in batch
            ],
        }

        try:
            result = model.invoke([
                SystemMessage(
                    content=RELEVANCE_SYSTEM_PROMPT
                ),
                HumanMessage(
                    content=json.dumps(context)
                ),
            ])

            if not isinstance(result, RelevanceBatch):
                raise ValueError("Invalid relevance response")

        except Exception as error:
            errors.append(
                f"Relevance batch failed: "
                f"{type(error).__name__}"
            )
            continue

        decisions = {}
        valid_ids = {job.id for job in batch}

        for assessment in result.results:

            if assessment.posting_id not in valid_ids:
                warnings.append(
                    "Unknown posting ID returned by relevance model."
                )
                continue

            if assessment.posting_id in decisions:
                warnings.append(
                    "Duplicate relevance assessment ignored."
                )
                continue

            decisions[assessment.posting_id] = assessment

        for posting in batch:

            assessment = decisions.get(posting.id)

            if assessment is None:
                warnings.append(
                    f"Missing relevance assessment for {posting.id}."
                )
                continue

            if assessment.relevant:
                relevant.append(posting)

    if len(relevant) < settings.min_postings:
        warnings.append(
            f"Only {len(relevant)} relevant postings available; "
            f"minimum target is {settings.min_postings}."
        )

    return {
        "relevant_postings": relevant,
        "warnings": warnings,
        "errors": errors,
        "status": "processing",
    }
