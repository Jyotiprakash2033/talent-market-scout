
import logging

from threading import Lock
from uuid import uuid4

from langgraph.types import Command

from src.api.schemas import (
    ClarificationResponse,
    RunResponse,
    MarketReport,
)
from src.graph import graph
from src.state import create_initial_state

logger = logging.getLogger(__name__)


class RunNotFoundError(Exception):
    pass


class RunConflictError(Exception):
    pass


class AgentService:

    def __init__(self):

        self._sessions: dict[str, RunResponse] = {}

        self._locks: dict[str, Lock] = {}

        self._registry_lock = Lock()

    @staticmethod
    def _config(thread_id: str) -> dict:

        return {
            "configurable": {
                "thread_id": thread_id,
            }
        }

    def _get_lock(self, thread_id: str):

        with self._registry_lock:

            lock = self._locks.get(thread_id)

            if lock is None:

                raise RunNotFoundError(
                    "Execution session not found."
                )

            return lock

    def _store_response(
        self,
        response: RunResponse,
    ) -> RunResponse:

        with self._registry_lock:

            self._sessions[
                response.thread_id
            ] = response

        return response

    @staticmethod
    def _build_response(
        thread_id: str,
        result: dict,
    ) -> RunResponse:

        warnings = result.get("warnings", [])

        errors = result.get("errors", [])

        interrupts = result.get(
            "__interrupt__",
            [],
        )

        if interrupts:

            payload = interrupts[0].value

            return RunResponse(
                thread_id=thread_id,
                status="awaiting_clarification",
                clarification=ClarificationResponse(
                    questions=payload["questions"],
                    reason=payload.get("reason", ""),
                    round=payload.get("round", 0),
                ),
                warnings=warnings,
                errors=errors,
            )

        report = result.get("report")

        if (
            result.get("status") == "completed"
            and report is not None
        ):

            return RunResponse(
                thread_id=thread_id,
                status="completed",
                report=report,
                warnings=warnings,
                errors=errors,
            )

        return RunResponse(
            thread_id=thread_id,
            status="failed",
            warnings=warnings,
            errors=errors or [
                "Agent execution did not produce a report."
            ],
        )

    def _execute(
        self,
        thread_id: str,
        graph_input,
    ) -> RunResponse:

        try:

            result = graph.invoke(
                graph_input,
                config=self._config(thread_id),
            )

            response = self._build_response(
                thread_id,
                result,
            )

        except Exception as error:

            logger.error(
                "Agent execution failed for thread %s (%s)",
                thread_id,
                type(error).__name__,
            )

            response = RunResponse(
                thread_id=thread_id,
                status="failed",
                errors=["Agent execution failed."],
            )

        return self._store_response(response)

    def start_run(
        self,
        request: str,
    ) -> RunResponse:

        thread_id = str(uuid4())

        with self._registry_lock:

            lock = Lock()

            self._locks[thread_id] = lock

            self._sessions[thread_id] = RunResponse(
                thread_id=thread_id,
                status="processing",
            )

        with lock:

            return self._execute(
                thread_id,
                create_initial_state(request),
            )

    def resume_run(
        self,
        thread_id: str,
        answer: str,
    ) -> RunResponse:

        lock = self._get_lock(thread_id)

        acquired = lock.acquire(
            blocking=False,
        )

        if not acquired:

            raise RunConflictError(
                "This execution is already processing."
            )

        try:

            current = self.get_run(thread_id)

            if current.status != "awaiting_clarification":

                raise RunConflictError(
                    "This execution is not awaiting clarification."
                )

            self._store_response(
                RunResponse(
                    thread_id=thread_id,
                    status="processing",
                    warnings=current.warnings,
                    errors=current.errors,
                )
            )

            return self._execute(
                thread_id,
                Command(resume=answer),
            )

        finally:

            lock.release()

    def get_run(
        self,
        thread_id: str,
    ) -> RunResponse:

        with self._registry_lock:

            response = self._sessions.get(
                thread_id
            )

            if response is None:

                raise RunNotFoundError(
                    "Execution session not found."
                )

            return response

    def get_report(
        self,
        thread_id: str,
    ) -> MarketReport:

        response = self.get_run(thread_id)

        if (
            response.status != "completed"
            or response.report is None
        ):

            raise RunConflictError(
                "A completed report is not available "
                "for this execution."
            )

        return response.report


agent_service = AgentService()
