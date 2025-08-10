from fastapi import APIRouter, HTTPException, Query
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
import asyncio
import math

from app.api.v1.models import (
    AnalysisResponse,
    RepoSummary,
    AggregateMetrics,
    PRQuality,
    SWOT,
    IssueInteractionScore,
    IssueInteraction,
)
from app.services import github_service, ai_service

router = APIRouter()


@router.get("/analysis/{username}", response_model=AnalysisResponse)
async def get_repo_analysis(
    username: str,
    repo: str = Query(..., description="Repository in 'owner/repo' format"),
    time_range_days: int = Query(
        default=365, description="Analysis time range in days"
    ),
    include_open: bool = Query(default=True, description="Include open PRs"),
    include_draft: bool = Query(default=True, description="Include draft PRs"),
):
    """Get comprehensive analysis of user's contributions to a repository"""
    try:
        # Parse repo owner and name
        if "/" in repo:
            owner, repo_name = repo.split("/", 1)
        else:
            # For upstream repositories, we should always expect owner/repo format
            # If no "/" is provided, this might be an error in the frontend
            raise HTTPException(
                status_code=400,
                detail="Repository name must be in 'owner/repo' format for upstream repositories",
            )

        # Get repository info
        repo_data = github_service.get_repo(owner, repo_name)
        repo_summary = RepoSummary(
            name=repo_data["name"],
            full_name=repo_data["full_name"],
            description=repo_data.get("description"),
            stars=repo_data["stargazers_count"],
            fork=repo_data["fork"],
        )

        # Calculate time range
        since = datetime.now(timezone.utc) - timedelta(days=time_range_days)

        # Concurrently fetch PRs for different states
        async def fetch_prs_by_state(state):
            return await asyncio.to_thread(
                github_service.list_user_prs_in_repo,
                owner,
                repo_name,
                username,
                [state],
                since,
                per_state_limit=10,
            )

        tasks = {
            "closed": asyncio.create_task(fetch_prs_by_state("closed")),
        }
        if include_open:
            tasks["open"] = asyncio.create_task(fetch_prs_by_state("open"))
        if include_draft:
            tasks["draft"] = asyncio.create_task(fetch_prs_by_state("draft"))

        # Wait for all PR fetching tasks
        results = await asyncio.gather(*tasks.values())

        # Map results back to states
        prs_by_state = dict(zip(tasks.keys(), results))

        # Combine all PR data for further processing if needed
        all_prs_data = [pr for pr_list in prs_by_state.values() for pr in pr_list]

        # Get counts directly from the fetched data
        num_prs_closed = len(prs_by_state.get("closed", []))
        num_prs_open = len(prs_by_state.get("open", []))
        num_prs_draft = len(prs_by_state.get("draft", []))

        # Initialize metrics
        total_lines_added = 0
        total_lines_deleted = 0
        num_prs_merged = 0
        pr_lifecycle_days = []
        pr_size_distribution = {"small": 0, "medium": 0, "large": 0}

        # Process PRs with concurrent API calls and AI analysis
        prs_analysis = []
        pr_quality_scores = []

        # Helper function to process a single PR
        async def process_pr(pr_data):
            try:
                # Get detailed PR info, diff, and run AI analysis concurrently
                pr_details_task = asyncio.create_task(
                    asyncio.to_thread(
                        github_service.get_pr_details,
                        owner,
                        repo_name,
                        pr_data["number"],
                    )
                )
                pr_diff_task = asyncio.create_task(
                    asyncio.to_thread(
                        github_service.get_pr_diff, owner, repo_name, pr_data["number"]
                    )
                )

                # Wait for both GitHub API calls
                pr_details, diff = await asyncio.gather(pr_details_task, pr_diff_task)

                # Run AI analysis concurrently with other processing
                ai_task = asyncio.create_task(
                    ai_service.evaluate_pr(
                        repo_data["full_name"],
                        pr_data["number"],
                        pr_details["title"],
                        pr_details.get("body", ""),
                        diff,
                    )
                )

                additions = pr_details.get("additions", 0)
                deletions = pr_details.get("deletions", 0)
                changed_files = pr_details.get("changed_files", 0)

                # Calculate lifecycle for closed PRs
                lifecycle = None
                if pr_details["state"] == "closed" and pr_details.get("closed_at"):
                    created_at = datetime.fromisoformat(
                        pr_details["created_at"].replace("Z", "+00:00")
                    )
                    closed_at = datetime.fromisoformat(
                        pr_details["closed_at"].replace("Z", "+00:00")
                    )
                    lifecycle = (closed_at - created_at).days

                # Wait for AI analysis
                try:
                    ai_result = await ai_task
                    swot = SWOT(
                        **ai_result.get(
                            "swot",
                            {
                                "strengths": [],
                                "weaknesses": [],
                                "opportunities": [],
                                "threats": [],
                            },
                        )
                    )
                    quality_score = ai_result.get("quality_score", 6.0)
                    suggestions = ai_result.get("suggestions", [])
                except Exception:
                    # Fallback if AI analysis fails
                    swot = SWOT(
                        strengths=[], weaknesses=[], opportunities=[], threats=[]
                    )
                    quality_score = 6.0
                    suggestions = []

                return {
                    "pr_quality": PRQuality(
                        pr_number=pr_details["number"],
                        title=pr_details["title"],
                        state=pr_details["state"],
                        additions=additions,
                        deletions=deletions,
                        changed_files=changed_files,
                        created_at=pr_details["created_at"],
                        closed_at=pr_details.get("closed_at"),
                        merged=pr_details.get("merged", False),
                        quality_score=quality_score,
                        swot=swot,
                        suggestions=suggestions,
                    ),
                    "metrics": {
                        "additions": additions,
                        "deletions": deletions,
                        "state": pr_details["state"],
                        "draft": pr_details.get("draft", False),
                        "merged": pr_details.get("merged", False),
                        "lifecycle": lifecycle,
                        "quality_score": quality_score,
                    },
                }
            except Exception as e:
                # Return minimal data if PR processing fails
                return {
                    "pr_quality": None,
                    "metrics": {
                        "additions": 0,
                        "deletions": 0,
                        "state": "unknown",
                        "draft": False,
                        "merged": False,
                        "lifecycle": None,
                        "quality_score": 6.0,
                    },
                }

        # Process PRs concurrently (limit to 8 for performance and to reduce API calls)
        pr_tasks = [process_pr(pr_data) for pr_data in all_prs_data[:8]]
        pr_results = await asyncio.gather(*pr_tasks)

        # Aggregate results
        for result in pr_results:
            if result["pr_quality"]:
                prs_analysis.append(result["pr_quality"])

            metrics = result["metrics"]
            total_lines_added += metrics["additions"]
            total_lines_deleted += metrics["deletions"]

            # Count PR states (already have counts, just need to handle merged and lifecycle)
            if metrics["merged"]:
                num_prs_merged += 1

            state = metrics["state"]
            if state == "closed":
                if metrics["lifecycle"] is not None:
                    pr_lifecycle_days.append(metrics["lifecycle"])

            # PR size distribution
            additions = metrics["additions"]
            if additions < 50:
                pr_size_distribution["small"] += 1
            elif additions < 200:
                pr_size_distribution["medium"] += 1
            else:
                pr_size_distribution["large"] += 1

            # Store quality scores for weighted average
            pr_quality_scores.append(
                (metrics["quality_score"], additions + metrics["deletions"])
            )

        # Calculate aggregate metrics
        code_churn_rate = (
            total_lines_deleted / max(total_lines_added, 1)
            if total_lines_added > 0
            else 0
        )
        avg_pr_lifecycle_days = (
            sum(pr_lifecycle_days) / len(pr_lifecycle_days)
            if pr_lifecycle_days
            else None
        )
        merge_ratio = (
            num_prs_merged / max(num_prs_closed, 1) if num_prs_closed > 0 else None
        )

        # Run review and issue analysis concurrently
        async def get_review_ratio():
            try:
                reviews_authored = await asyncio.to_thread(
                    github_service.count_reviews_authored,
                    owner,
                    repo_name,
                    username,
                    since,
                )
                total_prs_created = len(all_prs_data)
                return (
                    reviews_authored / max(total_prs_created, 1)
                    if total_prs_created > 0
                    else 0
                )
            except Exception:
                return None

        async def get_issue_interactions():
            try:
                issues_data = await asyncio.to_thread(
                    github_service.search_issues_user_interacted,
                    owner,
                    repo_name,
                    username,
                    10,
                )

                # Process issue comments concurrently
                async def process_issue(issue):
                    try:
                        comments = await asyncio.to_thread(
                            github_service.get_issue_comments,
                            owner,
                            repo_name,
                            issue["number"],
                        )
                        user_comments = [
                            c
                            for c in comments
                            if c.get("user", {}).get("login") == username
                        ]
                        if user_comments:
                            snippet = (
                                user_comments[0]["body"][:200] + "..."
                                if len(user_comments[0]["body"]) > 200
                                else user_comments[0]["body"]
                            )
                            return {
                                "interaction": IssueInteraction(
                                    issue_number=issue["number"],
                                    url=issue["html_url"],
                                    snippet=snippet,
                                ),
                                "snippet": f"Issue #{issue['number']}: {snippet}",
                            }
                    except Exception:
                        pass
                    return None

                # Process issues concurrently
                issue_tasks = [process_issue(issue) for issue in issues_data[:10]]
                issue_results = await asyncio.gather(*issue_tasks)

                issue_interactions = []
                messages_snippets = []
                for result in issue_results:
                    if result:
                        issue_interactions.append(result["interaction"])
                        messages_snippets.append(result["snippet"])

                # AI analysis of issue interactions
                if messages_snippets:
                    issue_ai_result = await ai_service.evaluate_issue_interactions(
                        "\n\n".join(messages_snippets)
                    )
                    issue_quality_score = issue_ai_result.get("quality_score", 6.0)
                    observations = issue_ai_result.get("observations", [])
                else:
                    issue_quality_score = None
                    observations = []

                return {
                    "score": IssueInteractionScore(
                        last_10_sample=issue_interactions,
                        quality_score=issue_quality_score,
                        observations=observations,
                    ),
                    "count": len(issues_data),
                }

            except Exception:
                return {
                    "score": IssueInteractionScore(
                        last_10_sample=[],
                        quality_score=None,
                        observations=["Could not fetch issue interactions"],
                    ),
                    "count": 0,
                }

        # Run both concurrently
        review_ratio_task = asyncio.create_task(get_review_ratio())
        issues_task = asyncio.create_task(get_issue_interactions())

        review_contribution_ratio, issue_result = await asyncio.gather(
            review_ratio_task, issues_task
        )
        issue_interaction_score = issue_result["score"]
        num_issues_interacted = issue_result["count"]

        # Calculate contribution quality score (weighted average)
        if pr_quality_scores:
            total_weighted_score = sum(
                score * math.log(1 + weight) for score, weight in pr_quality_scores
            )
            total_weights = sum(math.log(1 + weight) for _, weight in pr_quality_scores)
            contribution_quality_score = (
                total_weighted_score / total_weights if total_weights > 0 else 6.0
            )
        else:
            contribution_quality_score = None

        # Bus factor (simplified heuristic)
        bus_factor_contribution = (
            min(1.0, (total_lines_added + total_lines_deleted) / 10000)
            if total_lines_added + total_lines_deleted > 0
            else 0
        )

        metrics = AggregateMetrics(
            total_lines_added=total_lines_added,
            total_lines_deleted=total_lines_deleted,
            code_churn_rate=round(code_churn_rate, 3),
            num_prs_open=num_prs_open,
            num_prs_draft=num_prs_draft,
            num_prs_closed=num_prs_closed,
            num_prs_merged=num_prs_merged,
            num_issues_interacted=num_issues_interacted,
            avg_pr_lifecycle_days=(
                round(avg_pr_lifecycle_days, 1) if avg_pr_lifecycle_days else None
            ),
            review_contribution_ratio=(
                round(review_contribution_ratio, 2)
                if review_contribution_ratio
                else None
            ),
            bus_factor_contribution=round(bus_factor_contribution, 3),
            pr_size_distribution=pr_size_distribution,
            time_to_first_review_days_avg=None,  # TODO: Implement if needed
            merge_ratio=round(merge_ratio, 2) if merge_ratio else None,
        )

        notes = []
        if len(all_prs_data) > 8:
            notes.append(
                f"Analysis limited to 8 most recent PRs (found {len(all_prs_data)} total)"
            )
        notes.append(
            f"API calls optimized - using GitHub search instead of repository scanning"
        )

        return AnalysisResponse(
            repo=repo_summary,
            metrics=metrics,
            contribution_quality_score=(
                round(contribution_quality_score, 1)
                if contribution_quality_score
                else None
            ),
            issue_interaction_quality=issue_interaction_score,
            prs=prs_analysis,
            notes=notes,
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Analysis failed: {str(e)}")
