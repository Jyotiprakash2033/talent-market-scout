
"use client";

import { useState, type FormEvent } from "react";
import { MessageSquare, ArrowRight } from "lucide-react";
import type { ClarificationResponse } from "@/types/api";

interface ClarificationFormProps {
  clarification: ClarificationResponse;
  onSubmit: (answer: string) => Promise<void>;
  disabled: boolean;
}

export default function ClarificationForm({
  clarification,
  onSubmit,
  disabled,
}: ClarificationFormProps) {
  const [answer, setAnswer] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!answer.trim() || disabled) return;

    await onSubmit(answer.trim());
  }

  return (
    <section className="panel border-amber-200 p-6 sm:p-8">
      <div className="mb-5 flex items-start gap-4">
        <div className="rounded-xl bg-amber-50 p-3 text-amber-700">
          <MessageSquare size={22} />
        </div>

        <div>
          <p className="text-xs font-medium text-amber-700">
            CLARIFICATION REQUIRED
          </p>

          <h2 className="mt-1 text-lg font-semibold">
            Help us refine your hiring request
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            {clarification.reason}
          </p>
        </div>
      </div>

      <div className="space-y-3 rounded-xl bg-slate-50 p-4">
        {clarification.questions.map((question, index) => (
          <div
            key={`${index}-${question}`}
            className="flex gap-3 text-sm text-slate-700"
          >
            <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-slate-200 bg-white text-xs font-semibold">
              {index + 1}
            </span>

            <p className="pt-0.5">{question}</p>
          </div>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="mt-6">
        <label
          htmlFor="clarification-answer"
          className="mb-2 block text-sm font-medium"
        >
          Your response
        </label>

        <textarea
          id="clarification-answer"
          value={answer}
          onChange={(event) => setAnswer(event.target.value)}
          disabled={disabled}
          maxLength={4000}
          rows={4}
          required
          placeholder="Answer the questions above in your own words..."
          className="field resize-y"
        />

        <div className="mt-5 flex items-center justify-between gap-4">
          <p className="text-xs text-slate-500">
            Clarification round {clarification.round}
          </p>

          <button
            type="submit"
            disabled={disabled || !answer.trim()}
            className="primary-button"
          >
            Continue research
            <ArrowRight size={16} />
          </button>
        </div>
      </form>
    </section>
  );
}
