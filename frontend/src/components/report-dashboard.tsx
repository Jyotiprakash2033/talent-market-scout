
"use client";

import { useState, type ReactNode } from "react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import {
  Download,
  ExternalLink,
  FileText,
  ShieldCheck,
  Search,
  Info,
} from "lucide-react";

import type {
  MarketReport,
  ConfidenceLevel,
  SkillFrequency,
} from "@/types/api";

import { getDownloadUrl } from "@/lib/api";


interface DashboardProps {
  report: MarketReport;
  threadId: string;
}

function ConfidenceTag({
  level,
}: {
  level: ConfidenceLevel;
}) {
  const colors = {
    High: "bg-emerald-50 text-emerald-700",
    Medium: "bg-blue-50 text-blue-700",
    Low: "bg-amber-50 text-amber-800",
  };

  return (
    <span
      className={`inline-flex rounded-md px-2.5 py-1 text-xs font-medium ${colors[level]}`}
    >
      {level} confidence
    </span>
  );
}


function Metric({
  label,
  value,
  detail,
}: {
  label: string;
  value: string | number;
  detail: string;
}) {
  return (
    <div className="panel p-5">
      <p className="text-sm text-slate-500">{label}</p>

      <p className="mt-2 text-2xl font-semibold tracking-tight">
        {value}
      </p>

      <p className="mt-2 text-xs text-slate-500">
        {detail}
      </p>
    </div>
  );
}


function Section({
  id,
  title,
  subtitle,
  children,
}: {
  id?: string;
  title: string;
  subtitle?: string;
  children: ReactNode;
}) {
  return (
    <section id={id} className="panel min-w-0 p-6">
      <h2 className="text-lg font-semibold text-slate-900">
        {title}
      </h2>

      {subtitle && (
        <p className="mt-1 text-sm text-slate-500">
          {subtitle}
        </p>
      )}

      <div className="mt-5">{children}</div>
    </section>
  );
}


function NotesList({
  items,
}: {
  items: string[];
}) {
  if (!items.length) {
    return (
      <p className="text-sm text-slate-500">
        None recorded.
      </p>
    );
  }

  return (
    <ul className="list-disc space-y-2 pl-5 text-sm leading-relaxed text-slate-600">
      {items.map((item, index) => (
        <li key={index}>{item}</li>
      ))}
    </ul>
  );
}


function money(value: number, currency: string) {
  try {
    return new Intl.NumberFormat(
      currency === "INR" ? "en-IN" : "en-US",
      {
        style: "currency",
        currency,
        maximumFractionDigits: 0,
      },
    ).format(value);
  } catch {
    return `${currency} ${value.toLocaleString("en-US")}`;
  }
}


function percent(value: number) {
  return `${value.toFixed(1)}%`;
}


function safeUrl(value: string | null): string | null {
  if (!value) return null;

  try {
    const url = new URL(value);

    return ["http:", "https:"].includes(url.protocol)
      ? url.href
      : null;
  } catch {
    return null;
  }
}


function SkillChart({
  skills,
}: {
  skills: SkillFrequency[];
}) {
  const data = skills.slice(0, 10).map((skill) => ({
    name: skill.skill,
    percentage: skill.percentage,
    count: skill.posting_count,
  }));

  if (!data.length) {
    return (
      <p className="text-sm text-slate-500">
        No skill evidence available.
      </p>
    );
  }

  return (
    <>
      <div className="h-80 min-w-0">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            layout="vertical"
            margin={{
              top: 5,
              right: 20,
              bottom: 5,
              left: 12,
            }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              horizontal={false}
              stroke="#e2e8f0"
            />

            <XAxis
              type="number"
              domain={[0, 100]}
              unit="%"
              tick={{ fontSize: 11 }}
            />

            <YAxis
              type="category"
              dataKey="name"
              width={115}
              tick={{ fontSize: 11 }}
            />

            <Tooltip />

            <Bar
              dataKey="percentage"
              name="Posting frequency (%)"
              fill="#0f766e"
              radius={[0, 4, 4, 0]}
              barSize={17}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-3 space-y-2">
        {skills.slice(0, 10).map((skill) => (
          <div
            key={skill.skill}
            className="flex justify-between gap-3 border-b border-slate-100 py-2 text-xs"
          >
            <span>{skill.skill}</span>

            <span className="text-right text-slate-500">
              {skill.posting_count} postings
              {" · "}
              {percent(skill.percentage)}
            </span>
          </div>
        ))}
      </div>
    </>
  );
}


const categoryLabels = {
  demand: "Market demand",
  compensation: "Compensation",
  skills: "Skills",
  job_title: "Job title",
};


export default function ReportDashboard({
  report,
  threadId,
}: DashboardProps) {
  const [evidenceSearch, setEvidenceSearch] = useState("");
  const [evidenceLimit, setEvidenceLimit] = useState(10);

  const analysis = report.market_analysis;
  const demand = analysis.demand;
  const compensation = analysis.compensation;
  const skills = analysis.skills;
  const confidence = analysis.confidence;
  const notes = report.run_notes;

  const hiring = report.hiring_request;
  const outlook = report.hiring_outlook;

  const filteredEvidence = report.evidence.filter((item) =>
    [
      item.title,
      item.company,
      item.location,
      item.posting_id,
    ]
      .filter(Boolean)
      .join(" ")
      .toLowerCase()
      .includes(evidenceSearch.toLowerCase().trim()),
  );

  const evidenceMap = new Map(
    report.evidence.map((item) => [
      item.posting_id,
      item,
    ]),
  );

  function EvidenceDetails({
    ids,
  }: {
    ids: string[];
  }) {
    if (!ids.length) return null;

    return (
      <details className="mt-3 text-xs text-slate-500">
        <summary className="cursor-pointer text-teal-700">
          View supporting evidence ({ids.length})
        </summary>

        <ul className="mt-3 space-y-2">
          {ids.map((id) => {
            const item = evidenceMap.get(id);
            const url = safeUrl(item?.source_url ?? null);

            return (
              <li key={id}>
                {url ? (
                  <a
                    href={url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-teal-700 hover:underline"
                  >
                    {item?.title ?? id}
                    {" · "}
                    {item?.company ?? "Employer unavailable"}
                  </a>
                ) : (
                  <span>
                    {item?.title ?? id}
                    {" · "}
                    {item?.company ?? "Employer unavailable"}
                  </span>
                )}
              </li>
            );
          })}
        </ul>
      </details>
    );
  }

  return (
    <div className="min-w-0 space-y-6">

      {/* Report header */}

      <section className="panel p-6 sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-xs font-semibold tracking-wider text-teal-700">
              MARKET RESEARCH REPORT
            </p>

            <h2 className="mt-2 text-2xl font-semibold">
              {hiring.seniority ? `${hiring.seniority} ` : ""}
              {hiring.role ?? "Hiring market"}
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              {hiring.location ?? "Location unspecified"}
            </p>

            <p className="mt-2 text-xs text-slate-400">
              Generated: {new Date(report.generated_at).toLocaleString()}
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <a
              href={getDownloadUrl(threadId, "json")}
              className="secondary-button"
            >
              <Download size={16} />
              JSON
            </a>

            <a
              href={getDownloadUrl(threadId, "markdown")}
              className="secondary-button"
            >
              <FileText size={16} />
              Markdown
            </a>
          </div>
        </div>

        <div className="mt-6 flex flex-wrap gap-2">
          {hiring.work_mode && (
            <span className="rounded-md bg-slate-100 px-3 py-1 text-xs capitalize">
              {hiring.work_mode}
            </span>
          )}

          <ConfidenceTag level={confidence.overall.level} />
        </div>

        <p className="mt-5 text-sm leading-relaxed text-slate-700">
          {report.brief_summary}
        </p>
      </section>


      {/* Key metrics */}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Metric
          label="Relevant postings"
          value={demand.total_relevant_postings}
          detail={`From ${notes.total_collected_postings} collected postings`}
        />

        <Metric
          label="Unique employers"
          value={demand.unique_employers}
          detail={`${percent(demand.employer_coverage_pct)} employer coverage`}
        />

        <Metric
          label="Last 7 days"
          value={demand.postings_last_7_days}
          detail="Relevant postings with recent dates"
        />

        <Metric
          label="Salary disclosure"
          value={percent(compensation.disclosure_rate_pct)}
          detail={`${compensation.postings_with_disclosed_salary} disclosed salaries`}
        />
      </div>


      {/* Hiring outlook */}

      <Section
        title="Hiring outlook"
        subtitle="Evidence-informed assessment of hiring conditions"
      >
        <div className="flex flex-wrap items-center gap-3">
          <p className="text-2xl font-semibold text-slate-900">
            {outlook.classification}
          </p>

          <ConfidenceTag level={outlook.confidence} />
        </div>

        <p className="mt-4 text-sm leading-relaxed text-slate-600">
          {outlook.reason}
        </p>

        {outlook.limitations.length > 0 && (
          <div className="mt-4 rounded-lg bg-slate-50 p-4">
            <NotesList items={outlook.limitations} />
          </div>
        )}
      </Section>


      {/* Demand analysis */}

      <Section
        id="demand"
        title="Market demand"
        subtitle="Observed activity within the collected job posting sample"
      >
        <ConfidenceTag level={confidence.demand.level} />

        <div className="mt-5 grid gap-4 sm:grid-cols-3">
          <div className="rounded-lg bg-slate-50 p-4">
            <p className="text-xs text-slate-500">Last 7 days</p>
            <p className="mt-2 text-xl font-semibold">
              {demand.postings_last_7_days}
            </p>
          </div>

          <div className="rounded-lg bg-slate-50 p-4">
            <p className="text-xs text-slate-500">Last 30 days</p>
            <p className="mt-2 text-xl font-semibold">
              {demand.postings_last_30_days}
            </p>
          </div>

          <div className="rounded-lg bg-slate-50 p-4">
            <p className="text-xs text-slate-500">Date coverage</p>
            <p className="mt-2 text-xl font-semibold">
              {percent(demand.posting_date_coverage_pct)}
            </p>
          </div>
        </div>

        <div className="mt-6 grid gap-8 lg:grid-cols-2">
          <div>
            <h3 className="mb-3 text-sm font-semibold">
              Top employers
            </h3>

            {demand.top_employers.length ? (
              demand.top_employers.slice(0, 10).map((item) => (
                <div
                  key={item.employer}
                  className="flex justify-between gap-4 border-b border-slate-100 py-3 text-sm"
                >
                  <span>{item.employer}</span>
                  <span className="shrink-0 font-medium text-teal-700">
                    {item.posting_count}
                  </span>
                </div>
              ))
            ) : (
              <p className="text-sm text-slate-500">
                Employer information unavailable.
              </p>
            )}
          </div>

          <div>
            <h3 className="mb-3 text-sm font-semibold">
              Common job titles
            </h3>

            {demand.common_titles.length ? (
              demand.common_titles.slice(0, 10).map((item) => (
                <div
                  key={item.title}
                  className="flex justify-between gap-4 border-b border-slate-100 py-3 text-sm"
                >
                  <span>{item.title}</span>
                  <span className="shrink-0 font-medium text-teal-700">
                    {item.posting_count}
                  </span>
                </div>
              ))
            ) : (
              <p className="text-sm text-slate-500">
                No relevant job titles available.
              </p>
            )}
          </div>
        </div>

        <p className="mt-5 text-xs leading-relaxed text-slate-500">
          {confidence.demand.reason}
        </p>
      </Section>


      {/* Compensation */}

      <Section
        id="compensation"
        title="Compensation analysis"
        subtitle="Annualised disclosed salary observations, grouped by currency"
      >
        {compensation.statistics.length === 0 && (
          <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
            <Info size={19} className="shrink-0" />

            <p>
              Insufficient eligible salary observations.
              No salary benchmark can be established from
              the available evidence.
            </p>
          </div>
        )}

        <div className="space-y-4">
          {compensation.statistics.map((stat) => {
            const assessment = confidence.compensation.find(
              (item) => item.currency === stat.currency,
            )?.assessment;

            return (
              <div
                key={stat.currency}
                className="rounded-xl border border-slate-200 p-5"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <p className="text-sm font-medium">
                    {stat.currency} · Annual compensation
                  </p>

                  {assessment && (
                    <ConfidenceTag level={assessment.level} />
                  )}
                </div>

                <p className="mt-4 text-xs text-slate-500">
                  Median salary midpoint
                </p>

                <p className="mt-1 text-3xl font-semibold">
                  {money(stat.median, stat.currency)}
                </p>

                <div className="mt-5 rounded-lg bg-teal-50 p-4">
                  <p className="text-xs font-medium text-teal-800">
                    Middle 50% of salary midpoints
                  </p>

                  <p className="mt-2 text-lg font-semibold text-teal-900">
                    {money(stat.percentile_25, stat.currency)}
                    {" – "}
                    {money(stat.percentile_75, stat.currency)}
                  </p>
                </div>

                <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                  <div>
                    <p className="text-xs text-slate-500">
                      Minimum midpoint
                    </p>
                    <p className="mt-1 font-medium">
                      {money(stat.minimum, stat.currency)}
                    </p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">
                      Maximum midpoint
                    </p>
                    <p className="mt-1 font-medium">
                      {money(stat.maximum, stat.currency)}
                    </p>
                  </div>
                </div>

                <p className="mt-5 text-xs text-slate-500">
                  Sample size: {stat.sample_size} observations
                </p>

                {assessment && (
                  <p className="mt-2 text-xs text-slate-500">
                    {assessment.reason}
                  </p>
                )}
              </div>
            );
          })}
        </div>

        <div className="mt-5 grid gap-3 sm:grid-cols-2">
          <div className="rounded-lg bg-slate-50 p-4 text-sm">
            <p className="text-slate-500">Valid observations</p>
            <p className="mt-2 text-xl font-semibold">
              {compensation.valid_salary_observations}
            </p>
          </div>

          <div className="rounded-lg bg-slate-50 p-4 text-sm">
            <p className="text-slate-500">Unverified observations</p>
            <p className="mt-2 text-xl font-semibold">
              {compensation.unverified_salary_observations}
            </p>
          </div>
        </div>

        <div className="mt-5">
          <NotesList items={compensation.limitations} />
        </div>
      </Section>


      {/* Skills */}

      <Section
        id="skills"
        title="Skills intelligence"
        subtitle="Frequency of explicitly requested skills in analysed postings"
      >
        <div className="flex flex-wrap items-center gap-3">
          <ConfidenceTag level={confidence.skills.level} />

          <p className="text-xs text-slate-500">
            {skills.analysed_postings} analysed postings
            {" · "}
            {percent(skills.extraction_coverage_pct)} coverage
          </p>
        </div>

        <div className="mt-6 grid gap-8 xl:grid-cols-2">
          <div className="min-w-0">
            <h3 className="mb-4 text-sm font-semibold">
              Technical skills
            </h3>

            <SkillChart skills={skills.technical_skills} />
          </div>

          <div className="min-w-0">
            <h3 className="mb-4 text-sm font-semibold">
              Non-technical skills
            </h3>

            <SkillChart skills={skills.non_technical_skills} />
          </div>
        </div>

        <p className="mt-5 text-xs text-slate-500">
          Percentages use successfully analysed postings as
          the denominator. Each skill is counted at most once
          per posting.
        </p>

        <div className="mt-4">
          <NotesList items={skills.limitations} />
        </div>
      </Section>


      {/* Market insights */}

      <Section
        title="Market insights"
        subtitle="Findings linked to supporting job posting evidence"
      >
        <div className="space-y-4">
          {report.market_insights.map((insight, index) => (
            <article
              key={index}
              className="rounded-xl border border-slate-200 p-5"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-xs font-medium text-teal-700">
                  {categoryLabels[insight.category]}
                </p>

                <ConfidenceTag level={insight.confidence} />
              </div>

              <h3 className="mt-3 font-semibold">
                {insight.title}
              </h3>

              <p className="mt-2 text-sm leading-relaxed text-slate-600">
                {insight.finding}
              </p>

              <p className="mt-3 text-xs text-slate-500">
                Evidence: {insight.evidence_count} postings
              </p>

              <EvidenceDetails ids={insight.evidence_ids} />
            </article>
          ))}
        </div>
      </Section>


      {/* Recommendations */}

      <Section
        title="Hiring recommendations"
        subtitle="Practical guidance based on the available evidence"
      >
        <div className="space-y-4">
          {report.hiring_recommendations.map((item, index) => (
            <article
              key={index}
              className="rounded-xl border border-slate-200 p-5"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-xs font-medium text-teal-700">
                  {categoryLabels[item.category]}
                </p>

                <ConfidenceTag level={item.confidence} />
              </div>

              <p className="mt-3 font-medium leading-relaxed">
                {item.recommendation}
              </p>

              <p className="mt-3 text-sm leading-relaxed text-slate-600">
                {item.rationale}
              </p>

              <p className="mt-3 text-xs text-slate-500">
                Evidence: {item.evidence_count} postings
              </p>

              <EvidenceDetails ids={item.evidence_ids} />
            </article>
          ))}
        </div>
      </Section>


      {/* Supporting evidence */}

      <Section
        id="evidence"
        title="Supporting evidence"
        subtitle={`${report.evidence.length} relevant postings in the evidence registry`}
      >
        <div className="relative mb-5">
          <Search
            size={18}
            className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-slate-400"
        />

          <input
            type="search"
            aria-label="Search supporting evidence"
            value={evidenceSearch}
            onChange={(event) => {
               setEvidenceSearch(event.target.value);
               setEvidenceLimit(10);
            }}
            placeholder="Search by job title, employer or location..."
            className="field"
            style={{
               paddingLeft: "44px",
               paddingRight: "16px",
               paddingTop: "12px",
               paddingBottom: "12px",
            }}
           />
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[550px] text-left text-sm">
            <thead className="bg-slate-50 text-xs text-slate-500">
              <tr>
                <th className="p-3 font-medium">Job title</th>
                <th className="p-3 font-medium">Employer</th>
                <th className="p-3 font-medium">Location</th>
                <th className="p-3 font-medium">Source</th>
              </tr>
            </thead>

            <tbody>
              {filteredEvidence.slice(0, evidenceLimit).map((item) => {
                const url = safeUrl(item.source_url);

                return (
                  <tr
                    key={item.posting_id}
                    className="border-b border-slate-100"
                  >
                    <td className="p-3 font-medium">
                      {item.title}
                    </td>

                    <td className="p-3 text-slate-600">
                      {item.company ?? "Unavailable"}
                    </td>

                    <td className="p-3 text-slate-600">
                      {item.location ?? "Unavailable"}
                    </td>

                    <td className="p-3">
                      {url ? (
                        <a
                          href={url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 text-teal-700 hover:underline"
                        >
                          View
                          <ExternalLink size={13} />
                        </a>
                      ) : (
                        <span className="text-xs text-slate-400">
                          Unavailable
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {!filteredEvidence.length && (
          <p className="py-8 text-center text-sm text-slate-500">
            No matching evidence found.
          </p>
        )}

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <p className="text-xs text-slate-500">
            Showing {Math.min(evidenceLimit, filteredEvidence.length)}
            {" of "}
            {filteredEvidence.length} postings
          </p>

          {filteredEvidence.length > evidenceLimit && (
            <button
              onClick={() => setEvidenceLimit((value) => value + 10)}
              className="secondary-button"
            >
              Show more
            </button>
          )}
        </div>
      </Section>


      {/* Confidence */}

      <Section
        title="Evidence confidence"
        subtitle="Confidence assessments produced by the backend"
      >
        <div className="flex items-start gap-3 rounded-lg bg-slate-50 p-4">
          <ShieldCheck
            size={22}
            className="shrink-0 text-teal-700"
          />

          <div>
            <ConfidenceTag level={confidence.overall.level} />

            <p className="mt-3 text-sm text-slate-600">
              {confidence.overall.reason}
            </p>
          </div>
        </div>

        <div className="mt-4 space-y-3">
          {[
            {
              label: "Demand",
              assessment: confidence.demand,
            },
            {
              label: "Skills",
              assessment: confidence.skills,
            },
            ...confidence.compensation.map((item) => ({
              label: `Compensation (${item.currency})`,
              assessment: item.assessment,
            })),
          ].map(({ label, assessment }) => (
            <div
              key={label}
              className="rounded-lg border border-slate-200 p-4"
            >
              <div className="flex flex-wrap justify-between gap-3">
                <p className="text-sm font-medium">{label}</p>

                <ConfidenceTag level={assessment.level} />
              </div>

              <p className="mt-2 text-xs text-slate-500">
                {assessment.evidence_count} evidence observations
                {" · "}
                {percent(assessment.coverage_pct)} coverage
              </p>

              <p className="mt-2 text-sm text-slate-600">
                {assessment.reason}
              </p>
            </div>
          ))}
        </div>
      </Section>


      {/* Execution details */}

      <Section
        id="run-notes"
        title="Run notes"
        subtitle="Transparent record of the research execution"
      >
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {[
            ["Collected postings", notes.total_collected_postings],
            ["Relevant postings", notes.relevant_postings],
            ["Analysed postings", notes.analysed_postings],
            ["Jobs API calls", notes.jobs_api_calls],
            ["Search expansions", notes.search_expansions],
            ["Clarification rounds", notes.clarification_history.length],
          ].map(([label, value]) => (
            <div
              key={label}
              className="rounded-lg bg-slate-50 p-4"
            >
              <p className="text-xs text-slate-500">{label}</p>

              <p className="mt-2 text-xl font-semibold">
                {value}
              </p>
            </div>
          ))}
        </div>

        <div className="mt-5 space-y-2 text-sm text-slate-600">
          <p>Model: {notes.llm_model}</p>
          <p>Jobs provider: {notes.jobs_provider}</p>
          <p>Original request: {notes.original_request}</p>
        </div>

        <div className="mt-6 space-y-4">
          <details className="rounded-lg border border-slate-200 p-4">
            <summary className="cursor-pointer text-sm font-medium">
              Clarification history
            </summary>

            <div className="mt-4 space-y-4">
              {notes.clarification_history.length === 0 && (
                <p className="text-sm text-slate-500">
                  No clarification required.
                </p>
              )}

              {notes.clarification_history.map((exchange, index) => (
                <div
                  key={index}
                  className="rounded-lg bg-slate-50 p-4"
                >
                  <p className="mb-3 text-xs font-medium">
                    Round {index + 1}
                  </p>

                  <NotesList items={exchange.questions} />

                  <p className="mt-3 text-sm text-slate-700">
                    Answer: {exchange.answers}
                  </p>
                </div>
              ))}
            </div>
          </details>

          <details className="rounded-lg border border-slate-200 p-4">
            <summary className="cursor-pointer text-sm font-medium">
              Search execution history
            </summary>

            <div className="mt-4 space-y-3">
              {notes.search_history.length === 0 && (
                <p className="text-sm text-slate-500">
                  No search history recorded.
                </p>
              )}

              {notes.search_history.map((entry, index) => (
                <pre
                  key={index}
                  className="overflow-x-auto whitespace-pre-wrap break-all rounded-lg bg-slate-50 p-4 text-xs leading-relaxed"
                >
                  {JSON.stringify(entry, null, 2)}
                </pre>
              ))}
            </div>
          </details>

          {[
            ["Assumptions", notes.assumptions],
            ["Warnings", notes.warnings],
            ["Errors", notes.errors],
            [
              "Research limitations",
              Array.from(
                new Set([
                  ...analysis.limitations,
                  ...notes.limitations,
                ]),
              ),
            ],
          ].map(([label, items]) => (
            <details
              key={label as string}
              className="rounded-lg border border-slate-200 p-4"
            >
              <summary className="cursor-pointer text-sm font-medium">
                {label as string}
              </summary>

              <div className="mt-4">
                <NotesList items={items as string[]} />
              </div>
            </details>
          ))}
        </div>
      </Section>
    </div>
  );
}
