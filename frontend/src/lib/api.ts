
import type {
  RunResponse,
  MarketReport,
  HealthResponse,
} from "@/types/api";

const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ||
  "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function apiRequest<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  let response: Response;

  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      cache: "no-store",
      headers: {
        "Content-Type": "application/json",
        ...options?.headers,
      },
    });
  } catch {
    throw new Error(
      "Unable to connect to the backend. Check that the FastAPI server is running.",
    );
  }

  if (!response.ok) {
    const body = await response.json().catch(() => null);

    const message =
      typeof body?.detail === "string"
        ? body.detail
        : `Request failed with HTTP ${response.status}.`;

    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export function checkHealth(): Promise<HealthResponse> {
  return apiRequest<HealthResponse>("/health");
}

export function startRun(
  request: string,
): Promise<RunResponse> {
  return apiRequest<RunResponse>("/api/runs", {
    method: "POST",
    body: JSON.stringify({ request }),
  });
}

export function resumeRun(
  threadId: string,
  answer: string,
): Promise<RunResponse> {
  return apiRequest<RunResponse>(
    `/api/runs/${encodeURIComponent(threadId)}/resume`,
    {
      method: "POST",
      body: JSON.stringify({ answer }),
    },
  );
}

export function getRun(
  threadId: string,
): Promise<RunResponse> {
  return apiRequest<RunResponse>(
    `/api/runs/${encodeURIComponent(threadId)}`,
  );
}

export function getReport(
  threadId: string,
): Promise<MarketReport> {
  return apiRequest<MarketReport>(
    `/api/runs/${encodeURIComponent(threadId)}/report`,
  );
}

export function getDownloadUrl(
  threadId: string,
  format: "json" | "markdown",
): string {
  return (
    `${API_URL}/api/runs/` +
    `${encodeURIComponent(threadId)}/download?format=${format}`
  );
}
