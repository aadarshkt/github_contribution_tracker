export interface RepoSummary {
  name: string;
  full_name: string;
  description?: string;
  stars: number;
  fork: boolean;
  forks_count?: number;
  language?: string;
  open_issues_count?: number;
  created_at?: string;
  updated_at?: string;
  size?: number; // Repository size in KB
  default_branch?: string;
}

export interface SWOT {
  strengths: string[];
  weaknesses: string[];
  opportunities: string[];
  threats: string[];
}

export interface PRQuality {
  pr_number: number;
  title: string;
  state: string;
  additions: number;
  deletions: number;
  changed_files: number;
  created_at: string;
  closed_at?: string;
  merged: boolean;
  quality_score?: number;
  swot?: SWOT;
  suggestions?: string[];
}

export interface IssueInteraction {
  issue_number: number;
  url: string;
  snippet: string;
}

export interface IssueInteractionScore {
  last_10_sample: IssueInteraction[];
  quality_score?: number;
  observations?: string[];
}

export interface AggregateMetrics {
  total_lines_added: number;
  total_lines_deleted: number;
  code_churn_rate: number;
  num_prs_open: number;
  num_prs_draft: number;
  num_prs_closed: number;
  num_prs_merged: number;
  num_issues_interacted: number;
  avg_pr_lifecycle_days?: number;
  review_contribution_ratio?: number;
  bus_factor_contribution?: number;
  pr_size_distribution: Record<string, number>;
  time_to_first_review_days_avg?: number;
  merge_ratio?: number;
}

export interface AnalysisResponse {
  repo: RepoSummary;
  metrics: AggregateMetrics;
  contribution_quality_score?: number;
  issue_interaction_quality: IssueInteractionScore;
  prs: PRQuality[];
  notes: string[];
}
