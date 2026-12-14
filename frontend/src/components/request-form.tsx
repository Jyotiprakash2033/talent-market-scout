
"use client";

import { useState, type FormEvent } from "react";
import { ArrowRight, Search } from "lucide-react";

interface RequestFormProps {
  onSubmit: (request: string) => Promise<void>;
  disabled: boolean;
}

const examples = [
  "Data Analyst, Bangalore",
  "Engineer, Texas",
  "Senior Backend Developer, London",
];

export default function RequestForm({
  onSubmit,
  disabled,
}: RequestFormProps) {
  const [request, setRequest] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!request.trim() || disabled) return;

    await onSubmit(request.trim());
  }

  return (
    <section className="panel p-6 sm:p-8">
      <div className="mb-6 flex items-start gap-4">
        <div className="rounded-xl bg-teal-50 p-3 text-teal-700">
          <Search size={22} />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-slate-900">
            Start market research
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Describe the role and hiring market you want to explore.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        <label
          htmlFor="hiring-request"
          className="mb-2 block text-sm font-medium"
        >
          Hiring request
        </label>

        <textarea
          id="hiring-request"
          value={request}
          onChange={(event) => setRequest(event.target.value)}
          disabled={disabled}
          maxLength={2000}
          rows={4}
          placeholder="e.g. Senior Software Engineer in Austin, Texas..."
          className="field resize-y"
          required
        />

        <div className="mt-2 flex justify-between text-xs text-slate-500">
          <span>Include role, location and seniority if known.</span>
          <span>{request.length}/2000</span>
        </div>

        <div className="mt-5">
          <p className="mb-2 text-xs font-medium text-slate-500">
            TRY AN EXAMPLE
          </p>

          <div className="flex flex-wrap gap-2">
            {examples.map((example) => (
              <button
                key={example}
                type="button"
                disabled={disabled}
                onClick={() => setRequest(example)}
                className="rounded-lg border border-slate-200 px-3 py-2 text-xs text-slate-600 transition hover:border-teal-400 hover:bg-teal-50 disabled:opacity-50"
              >
                {example}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-6 flex justify-end">
          <button
            type="submit"
            disabled={disabled || !request.trim()}
            className="primary-button"
          >
            Analyse market
            <ArrowRight size={17} />
          </button>
        </div>
      </form>
    </section>
  );
}
