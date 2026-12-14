
"use client";

import { useEffect, useRef, useState } from "react";

import {
  Activity,
  BarChart3,
  Database,
  Globe,
  LoaderCircle,
  Plus,
  ShieldCheck,
  TriangleAlert,
} from "lucide-react";

import RequestForm from "@/components/request-form";
import ClarificationForm from "@/components/clarification-form";
import ReportDashboard from "@/components/report-dashboard";

import {
  checkHealth,
  startRun,
  resumeRun,
} from "@/lib/api";

import type { RunResponse } from "@/types/api";

type ConnectionStatus = "checking" | "connected" | "offline";

export default function Home() {
  const [connection, setConnection] =
    useState<ConnectionStatus>("checking");

  const [run, setRun] = useState<RunResponse | null>(null);
  const [request, setRequest] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [formKey, setFormKey] = useState(0);

  const executionLock = useRef(false);

  useEffect(() => {
    let active = true;

    async function verifyBackend() {
      try {
        await checkHealth();

        if (active) {
          setConnection("connected");
        }
      } catch {
        if (active) {
          setConnection("offline");
        }
      }
    }

    void verifyBackend();

    return () => {
      active = false;
    };
  }, []);

  async function handleStart(value: string) {
    if (executionLock.current) return;

    executionLock.current = true;

    setRequest(value);
    setBusy(true);
    setRun(null);
    setError(null);

    try {
      const result = await startRun(value);

      setRun(result);
      setConnection("connected");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to start research.",
      );
    } finally {
      executionLock.current = false;
      setBusy(false);
    }
  }

  async function handleResume(answer: string) {
    if (
      !run ||
      run.status !== "awaiting_clarification" ||
      executionLock.current
    ) {
      return;
    }

    executionLock.current = true;

    setBusy(true);
    setError(null);

    try {
      const result = await resumeRun(
        run.thread_id,
        answer,
      );

      setRun(result);
      setConnection("connected");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to resume research.",
      );
    } finally {
      executionLock.current = false;
      setBusy(false);
    }
  }

  function resetWorkspace() {
    if (executionLock.current) return;

    setRun(null);
    setRequest("");
    setError(null);
    setFormKey((previous) => previous + 1);
  }

  async function reconnect() {
    setConnection("checking");

    try {
      await checkHealth();
      setConnection("connected");
    } catch {
      setConnection("offline");
    }
  }

  const report = run?.report;

  const reportAvailable =
    !busy &&
    run?.status === "completed" &&
    report != null;

  return (
    <div className="min-h-screen bg-slate-50">

      {/* Application header */}

      <header className="sticky top-0 z-50 border-b border-slate-800 bg-slate-950 text-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-5 py-4 sm:px-8">

          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-teal-600 p-2">
              <BarChart3 size={23} />
            </div>

            <div>
              <p className="text-sm font-semibold sm:text-base">
                Talent Market Scout
              </p>

              <p className="text-xs text-slate-400">
                AI-powered hiring intelligence
              </p>
            </div>
          </div>

          <button
            onClick={() => void reconnect()}
            disabled={connection === "checking"}
            title="Check backend connection"
            className="flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-xs"
          >
            <span
              className={`h-2 w-2 rounded-full ${
                connection === "connected"
                  ? "bg-emerald-400"
                  : connection === "offline"
                    ? "bg-red-400"
                    : "animate-pulse bg-amber-400"
              }`}
            />

            {connection === "connected"
              ? "Backend connected"
              : connection === "offline"
                ? "Backend offline"
                : "Connecting"}
          </button>

        </div>
      </header>


      {/* Application workspace */}

      <div className="mx-auto grid max-w-7xl gap-8 px-5 py-8 sm:px-8 lg:grid-cols-[220px_minmax(0,1fr)]">

        {/* Sidebar */}

        <aside className="space-y-6 lg:sticky lg:top-24 lg:self-start">

          <button
            onClick={resetWorkspace}
            disabled={busy}
            className="flex w-full items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-3 text-sm font-medium transition hover:border-teal-500 disabled:opacity-50"
          >
            <Plus size={17} />
            New research
          </button>

          <div className="hidden space-y-4 lg:block">

            <p className="text-xs font-semibold tracking-wider text-slate-400">
              {reportAvailable
                ? "REPORT NAVIGATION"
                : "RESEARCH CAPABILITIES"}
            </p>

            {[
              {
                label: "Market demand",
                icon: Globe,
                target: "#demand",
              },
              {
                label: "Compensation",
                icon: Activity,
                target: "#compensation",
              },
              {
                label: "Skills intelligence",
                icon: Database,
                target: "#skills",
              },
              {
                label: "Supporting evidence",
                icon: ShieldCheck,
                target: "#evidence",
              },
            ].map((item) => {
              const Icon = item.icon;

              const content = (
                <>
                  <Icon size={17} />
                  <span>{item.label}</span>
                </>
              );

              return reportAvailable ? (
                <a
                  key={item.label}
                  href={item.target}
                  className="flex items-center gap-3 rounded-md py-1 text-sm text-slate-600 transition hover:text-teal-700"
                >
                  {content}
                </a>
              ) : (
                <div
                  key={item.label}
                  className="flex items-center gap-3 text-sm text-slate-600"
                >
                  {content}
                </div>
              );
            })}

            {reportAvailable && (
              <a
                href="#run-notes"
                className="block py-1 text-sm text-slate-600 transition hover:text-teal-700"
              >
                Research run notes
              </a>
            )}

          </div>

          <div className="hidden rounded-xl border border-slate-200 bg-white p-4 lg:block">

            <p className="text-xs font-semibold text-slate-700">
              Research methodology
            </p>

            <p className="mt-2 text-xs leading-relaxed text-slate-500">
              Live job postings are collected, filtered and
              analysed. Findings include evidence counts and
              confidence assessments.
            </p>

          </div>

        </aside>


        {/* Main content */}

        <main className="min-w-0 space-y-6">

          <div>
            <p className="mb-2 text-xs font-semibold tracking-wider text-teal-700">
              RESEARCH WORKSPACE
            </p>

            <h1 className="text-3xl font-semibold tracking-tight text-slate-900">
              Talent market research
            </h1>

            <p className="mt-2 text-sm text-slate-500">
              Explore hiring demand, compensation and skills
              using job market evidence.
            </p>
          </div>


          {/* Backend connection warning */}

          {connection === "offline" && (
            <div
              role="alert"
              className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800"
            >
              The backend is unavailable. Start the FastAPI
              server and select the connection indicator
              to reconnect.
            </div>
          )}


          {/* HTTP or connection error */}

          {error && (
            <div
              role="alert"
              className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800"
            >
              <TriangleAlert
                size={19}
                className="shrink-0"
              />

              {error}
            </div>
          )}


          {/* Initial hiring request */}

          {!run && !busy && (
            <RequestForm
              key={formKey}
              onSubmit={handleStart}
              disabled={connection !== "connected"}
            />
          )}


          {/* Current research request */}

          {request && (run || busy) && (
            <div className="panel p-5">
              <p className="text-xs font-medium text-slate-500">
                CURRENT HIRING REQUEST
              </p>

              <p className="mt-2 font-medium text-slate-900">
                {request}
              </p>
            </div>
          )}


          {/* Processing indicator */}

          {busy && (
            <section
              role="status"
              aria-live="polite"
              className="panel p-10 text-center"
            >
              <LoaderCircle
                size={34}
                className="mx-auto animate-spin text-teal-600"
              />

              <h2 className="mt-5 font-semibold text-slate-900">
                Research in progress
              </h2>

              <p className="mx-auto mt-2 max-w-md text-sm leading-relaxed text-slate-500">
                The agent is processing your request.
                It may return clarification questions or
                a completed market report.
              </p>

              <p className="mt-4 text-xs text-slate-400">
                Please keep this page open during execution.
              </p>
            </section>
          )}


          {/* Human-in-the-loop clarification */}

          {!busy &&
            run?.status === "awaiting_clarification" &&
            run.clarification && (
              <ClarificationForm
                key={`${run.thread_id}-${run.clarification.round}`}
                clarification={run.clarification}
                onSubmit={handleResume}
                disabled={connection !== "connected"}
              />
            )}


          {/* Failed execution */}

          {!busy && run?.status === "failed" && (
            <section className="panel border-red-200 p-6">

              <h2 className="font-semibold text-red-700">
                Research could not be completed
              </h2>

              <div className="mt-3 space-y-2 text-sm text-slate-600">

                {run.errors.length > 0 ? (
                  run.errors.map((message, index) => (
                    <p key={index}>{message}</p>
                  ))
                ) : (
                  <p>
                    The agent did not produce a completed
                    report.
                  </p>
                )}

              </div>

              <button
                onClick={resetWorkspace}
                className="primary-button mt-5"
              >
                Start new research
              </button>

            </section>
          )}


          {/* Completed market report dashboard */}

          {!busy &&
            run?.status === "completed" &&
            report && (
              <ReportDashboard
                key={run.thread_id}
                report={report}
                threadId={run.thread_id}
              />
            )}


          {/* Unexpected missing report */}

          {!busy &&
            run?.status === "completed" &&
            !report && (
              <div
                role="alert"
                className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800"
              >
                The execution completed, but no report
                was returned by the backend.
              </div>
            )}


          {/* Research warnings */}

          {!busy && run && run.warnings.length > 0 && (
            <details className="panel p-5">

              <summary className="cursor-pointer text-sm font-medium text-amber-700">
                Research warnings ({run.warnings.length})
              </summary>

              <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-600">
                {run.warnings.map((warning, index) => (
                  <li key={index}>{warning}</li>
                ))}
              </ul>

            </details>
          )}


          {/* Session identifier */}

          {run && (
            <p className="break-all font-mono text-xs text-slate-400">
              Session: {run.thread_id}
            </p>
          )}


          {/* Footer */}

          <footer className="border-t border-slate-200 pt-5 text-xs leading-relaxed text-slate-400">
            Talent Market Scout · Evidence-based market
            research. Job postings indicate observed
            hiring demand, not candidate supply.
          </footer>

        </main>
      </div>
    </div>
  );
}
