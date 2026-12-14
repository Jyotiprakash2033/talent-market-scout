
export type RunStatus =
  | "processing"
  | "awaiting_clarification"
  | "completed"
  | "failed";

export type ConfidenceLevel = "High" | "Medium" | "Low";

export interface HiringRequest {
  role: string | null;
  location: string | null;
  country_code: string | null;
  seniority: string | null;
  currency: string | null;
  additional_details: string | null;
  work_mode: string | null;
}

export interface ClarificationResponse {
  questions: string[];
  reason: string;
  round: number;
}

export interface ConfidenceAssessment {
  level: ConfidenceLevel;
  evidence_count: number;
  coverage_pct: number;
  reason: string;
}

export interface EmployerCount {
  employer: string;
  posting_count: number;
}

export interface TitleCount {
  title: string;
  posting_count: number;
}

export interface DemandAnalysis {
  total_relevant_postings: number;
  unique_employers: number;
  postings_with_employer: number;
  employer_coverage_pct: number;
  top_employers: EmployerCount[];
  common_titles: TitleCount[];
  postings_last_7_days: number;
  postings_last_30_days: number;
  postings_with_date: number;
  posting_date_coverage_pct: number;
  analysis_timestamp: string;
}

export interface SalaryObservation {
  posting_id: string;
  currency: string;
  annual_min: number;
  annual_max: number;
  annual_midpoint: number;
  source: "provider" | "title" | "description";
  estimated: boolean | null;
}

export interface SalaryStatistics {
  currency: string;
  sample_size: number;
  minimum: number;
  maximum: number;
  median: number;
  percentile_25: number;
  percentile_75: number;
}

export interface CompensationAnalysis {
  total_relevant_postings: number;
  postings_with_disclosed_salary: number;
  disclosure_rate_pct: number;
  valid_salary_observations: number;
  estimated_salary_observations: number;
  unverified_salary_observations: number;
  statistics: SalaryStatistics[];
  observations: SalaryObservation[];
  limitations: string[];
}

export interface SkillFrequency {
  skill: string;
  posting_count: number;
  percentage: number;
  evidence_ids: string[];
}

export interface SkillsAnalysis {
  total_relevant_postings: number;
  analysed_postings: number;
  extraction_coverage_pct: number;
  postings_with_skills: number;
  unique_technical_skills: number;
  unique_non_technical_skills: number;
  technical_skills: SkillFrequency[];
  non_technical_skills: SkillFrequency[];
  limitations: string[];
}

export interface MarketConfidence {
  demand: ConfidenceAssessment;
  compensation: {
    currency: string;
    assessment: ConfidenceAssessment;
  }[];
  skills: ConfidenceAssessment;
  overall: ConfidenceAssessment;
}

export interface MarketAnalysis {
  demand: DemandAnalysis;
  compensation: CompensationAnalysis;
  skills: SkillsAnalysis;
  confidence: MarketConfidence;
  limitations: string[];
}

export interface MarketInsight {
  category: "demand" | "compensation" | "skills";
  title: string;
  finding: string;
  confidence: ConfidenceLevel;
  evidence_count: number;
  evidence_ids: string[];
}

export interface HiringRecommendation {
  category: "job_title" | "compensation" | "skills";
  recommendation: string;
  rationale: string;
  confidence: ConfidenceLevel;
  evidence_count: number;
  evidence_ids: string[];
}

export interface HiringOutlook {
  classification: "Favourable" | "Competitive" | "Hard to fill";
  reason: string;
  confidence: ConfidenceLevel;
  limitations: string[];
}

export interface EvidenceReference {
  posting_id: string;
  title: string;
  company: string | null;
  location: string | null;
  source_url: string | null;
  source: string;
  created_at: string | null;
}

export interface ClarificationExchange {
  questions: string[];
  answers: string;
}

export interface RunNotes {
  original_request: string;
  clarification_history: ClarificationExchange[];
  assumptions: string[];
  search_history: Record<string, unknown>[];
  warnings: string[];
  errors: string[];
  limitations: string[];
  total_collected_postings: number;
  relevant_postings: number;
  analysed_postings: number;
  jobs_api_calls: number;
  search_expansions: number;
  llm_model: string;
  jobs_provider: string;
}

export interface MarketReport {
  schema_version: string;
  generated_at: string;
  hiring_request: HiringRequest;
  brief_summary: string;
  market_insights: MarketInsight[];
  hiring_recommendations: HiringRecommendation[];
  hiring_outlook: HiringOutlook;
  market_analysis: MarketAnalysis;
  run_notes: RunNotes;
  evidence: EvidenceReference[];
}

export interface RunResponse {
  thread_id: string;
  status: RunStatus;
  clarification: ClarificationResponse | null;
  report: MarketReport | null;
  warnings: string[];
  errors: string[];
}

export interface HealthResponse {
  status: "ok";
  service: string;
  version: string;
}
