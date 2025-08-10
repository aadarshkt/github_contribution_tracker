import React from "react";
import { Code, GitPullRequest, MessageSquare, TrendingUp, BarChart3, Clock, Target, Zap } from "lucide-react";
import type { AnalysisResponse } from "../types/analysis.js";
import { MetricCard } from "./MetricCard";
import { QualityScore } from "./QualityScore";
import { SWOTAnalysis } from "./SWOTAnalysis";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";

interface DashboardProps {
  analysis: AnalysisResponse;
  isLoading?: boolean;
}

export const Dashboard: React.FC<DashboardProps> = ({ analysis, isLoading }) => {
  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-3 px-6 py-3 bg-blue-50 rounded-lg">
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
            <span className="text-blue-800 font-medium">Analyzing contributions... This may take 30-60 seconds</span>
          </div>
          <p className="text-sm text-gray-600 mt-2">Fetching PRs, running AI analysis, and processing metrics</p>
        </div>
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/3 mb-6 mx-auto"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            {[...Array(8)].map((_, i) => (
              <div key={i} className="h-32 bg-gray-200 rounded"></div>
            ))}
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="h-64 bg-gray-200 rounded"></div>
            <div className="h-64 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  const { repo, metrics, contribution_quality_score, issue_interaction_quality, prs, notes } = analysis;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">{repo.full_name}</h1>
        {repo.description && <p className="text-gray-600">{repo.description}</p>}
        <div className="flex items-center justify-center gap-4 mt-2 text-sm text-gray-500">
          <span>⭐ {repo.stars} stars</span>
          {repo.fork && <span>🍴 Fork</span>}
        </div>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Lines Added"
          value={metrics.total_lines_added.toLocaleString()}
          icon={Code}
          description="Total lines of code contributed"
        />
        <MetricCard
          title="Lines Deleted"
          value={metrics.total_lines_deleted.toLocaleString()}
          icon={Code}
          description={`Churn rate: ${(metrics.code_churn_rate * 100).toFixed(1)}%`}
        />
        <MetricCard
          title="PRs Merged"
          value={`${metrics.num_prs_merged}/${metrics.num_prs_closed}`}
          icon={GitPullRequest}
          description={`${((metrics.merge_ratio || 0) * 100).toFixed(1)}% merge rate`}
        />
        <MetricCard
          title="Issues Interacted"
          value={metrics.num_issues_interacted}
          icon={MessageSquare}
          description="Issues with your comments"
        />
        <MetricCard
          title="Review Ratio"
          value={metrics.review_contribution_ratio?.toFixed(2) || "N/A"}
          icon={TrendingUp}
          description="Reviews authored per PR created"
        />
        <MetricCard
          title="Bus Factor"
          value={`${((metrics.bus_factor_contribution || 0) * 100).toFixed(1)}%`}
          icon={Target}
          description="Your impact on the codebase"
        />
        <MetricCard
          title="Avg PR Lifecycle"
          value={metrics.avg_pr_lifecycle_days ? `${metrics.avg_pr_lifecycle_days} days` : "N/A"}
          icon={Clock}
          description="Time from creation to merge"
        />
        <MetricCard
          title="Open/Draft PRs"
          value={`${metrics.num_prs_open}/${metrics.num_prs_draft}`}
          icon={Zap}
          description="Currently active PRs"
        />
      </div>

      {/* Quality Scores */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <QualityScore
          title="Contribution Quality Score"
          score={contribution_quality_score}
          description="Based on AI analysis of your PRs"
        />
        <QualityScore
          title="Issue Interaction Quality"
          score={issue_interaction_quality.quality_score}
          description="Quality of your issue comments and discussions"
        />
      </div>

      {/* PR Size Distribution */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5" />
            PR Size Distribution
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{metrics.pr_size_distribution.small || 0}</div>
              <div className="text-sm text-gray-600">Small (&lt;50 lines)</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-yellow-600">{metrics.pr_size_distribution.medium || 0}</div>
              <div className="text-sm text-gray-600">Medium (50-200 lines)</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-red-600">{metrics.pr_size_distribution.large || 0}</div>
              <div className="text-sm text-gray-600">Large (&gt;200 lines)</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* SWOT Analysis - Combined from all PRs */}
      {prs.length > 0 && prs[0].swot && <SWOTAnalysis swot={prs[0].swot} />}

      {/* Recent PRs */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Pull Requests</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {prs.slice(0, 5).map((pr) => (
              <div key={pr.pr_number} className="border rounded-lg p-4">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className="font-medium">
                        #{pr.pr_number} {pr.title}
                      </h3>
                      <span
                        className={`px-2 py-1 rounded text-xs ${
                          pr.state === "open"
                            ? "bg-green-100 text-green-800"
                            : pr.merged
                            ? "bg-purple-100 text-purple-800"
                            : "bg-gray-100 text-gray-800"
                        }`}>
                        {pr.merged ? "Merged" : pr.state}
                      </span>
                    </div>
                    <div className="text-sm text-gray-600 mt-1">
                      +{pr.additions} -{pr.deletions} lines • {pr.changed_files} files
                    </div>
                    {pr.suggestions && pr.suggestions.length > 0 && (
                      <div className="mt-2">
                        <div className="text-sm font-medium text-gray-700">Suggestions:</div>
                        <ul className="text-sm text-gray-600 ml-4">
                          {pr.suggestions.slice(0, 2).map((suggestion, idx) => (
                            <li key={idx}>• {suggestion}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                  {pr.quality_score && (
                    <div className="text-right">
                      <div className="text-lg font-bold text-blue-600">{pr.quality_score.toFixed(1)}/10</div>
                      <div className="text-xs text-gray-500">Quality</div>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Issue Interaction Quality Details */}
      {issue_interaction_quality.observations && issue_interaction_quality.observations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Issue Interaction Insights</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {issue_interaction_quality.observations.map((observation, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-blue-500 mt-1">•</span>
                  <span className="text-sm">{observation}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}

      {/* Notes */}
      {notes.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Analysis Notes</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-1">
              {notes.map((note, idx) => (
                <li key={idx} className="text-sm text-gray-600">
                  • {note}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}
    </div>
  );
};
