from pydantic import BaseModel
from typing import List, Dict, Optional


class RepoSummary(BaseModel):
    name: str
    full_name: str
    description: Optional[str] = None
    stars: int
    fork: bool
    forks_count: Optional[int] = None
    language: Optional[str] = None
    open_issues_count: Optional[int] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    size: Optional[int] = None  # Repository size in KB
    default_branch: Optional[str] = None


class SWOT(BaseModel):
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]


class PRQuality(BaseModel):
    pr_number: int
    title: str
    state: str
    additions: int
    deletions: int
    changed_files: int
    created_at: str
    closed_at: Optional[str] = None
    merged: bool
    quality_score: Optional[float] = None
    swot: Optional[SWOT] = None
    suggestions: Optional[List[str]] = None


class IssueInteraction(BaseModel):
    issue_number: int
    url: str
    snippet: str


class IssueInteractionScore(BaseModel):
    last_10_sample: List[IssueInteraction]
    quality_score: Optional[float] = None
    observations: Optional[List[str]] = None


class AggregateMetrics(BaseModel):
    total_lines_added: int
    total_lines_deleted: int
    code_churn_rate: float
    num_prs_open: int
    num_prs_draft: int
    num_prs_closed: int
    num_prs_merged: int
    num_issues_interacted: int
    avg_pr_lifecycle_days: Optional[float] = None
    review_contribution_ratio: Optional[float] = None
    bus_factor_contribution: Optional[float] = None
    pr_size_distribution: Dict[str, int]
    time_to_first_review_days_avg: Optional[float] = None
    merge_ratio: Optional[float] = None


class AnalysisResponse(BaseModel):
    repo: RepoSummary
    metrics: AggregateMetrics
    contribution_quality_score: Optional[float] = None
    issue_interaction_quality: IssueInteractionScore
    prs: List[PRQuality]
    notes: List[str] = []
