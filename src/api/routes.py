
from typing import Literal

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
    Response,
)

from src.api.schemas import (
    StartRunRequest,
    ResumeRunRequest,
    RunResponse,
)

from src.api.service import (
    agent_service,
    RunNotFoundError,
    RunConflictError,
)

from src.schemas import MarketReport

from src.reporting.exporters import (
    render_json,
    render_markdown,
)


router = APIRouter(
    prefix="/api/runs",
    tags=["Agent Runs"],
)


@router.post(
    "",
    response_model=RunResponse,
)
def start_run(
    payload: StartRunRequest,
) -> RunResponse:

    return agent_service.start_run(
        payload.request
    )


@router.post(
    "/{thread_id}/resume",
    response_model=RunResponse,
)
def resume_run(
    thread_id: str,
    payload: ResumeRunRequest,
) -> RunResponse:

    try:

        return agent_service.resume_run(
            thread_id,
            payload.answer,
        )

    except RunNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except RunConflictError as exc:

        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.get(
    "/{thread_id}",
    response_model=RunResponse,
)
def get_run(
    thread_id: str,
) -> RunResponse:

    try:

        return agent_service.get_run(
            thread_id
        )

    except RunNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


def require_report(
    thread_id: str,
) -> MarketReport:

    try:

        return agent_service.get_report(
            thread_id
        )

    except RunNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except RunConflictError as exc:

        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.get(
    "/{thread_id}/report",
    response_model=MarketReport,
)
def get_report(
    thread_id: str,
) -> MarketReport:

    return require_report(thread_id)


@router.get(
    "/{thread_id}/download",
    response_class=Response,
)
def download_report(
    thread_id: str,
    format: Literal["json", "markdown"] = Query(
        default="json"
    ),
) -> Response:

    report = require_report(thread_id)

    if format == "json":

        content = render_json(report)

        media_type = "application/json"

        filename = "market-report.json"

    else:

        content = render_markdown(report)

        media_type = "text/markdown"

        filename = "market-report.md"

    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": (
                f'attachment; filename="{filename}"'
            ),
            "Cache-Control": "no-store",
        },
    )
