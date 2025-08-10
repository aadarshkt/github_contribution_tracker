from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from functools import lru_cache

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

GITHUB_API = "https://api.github.com"
DEFAULT_HEADERS = {
    "Accept": "application/vnd.github+json",
}
if settings.github_token:
    DEFAULT_HEADERS["Authorization"] = f"Bearer {settings.github_token}"


def _client() -> httpx.Client:
    return httpx.Client(base_url=GITHUB_API, headers=DEFAULT_HEADERS, timeout=30.0)


def get_user_repos(username: str) -> List[Dict[str, Any]]:
    """Get repositories owned by the user (keeping original functionality)"""
    params = {"per_page": 100, "type": "owner", "sort": "updated"}
    with _client() as client:
        r = client.get(f"/users/{username}/repos", params=params)
        r.raise_for_status()
        return r.json()


def get_user_contributed_repos(username: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Get repositories where the user has made contributions (upstream repos)"""
    import logging

    logger = logging.getLogger(__name__)
    logger.info(f"Fetching contributed repos for user: {username}")

    repos = []
    seen_repos = set()

    with _client() as client:
        # Search for PRs authored by the user across all repositories
        query = f"author:{username} is:pr"
        page = 1

        # First, collect all unique repository paths
        repo_paths_to_fetch = []

        while len(repo_paths_to_fetch) < limit:
            logger.info(f"Searching PRs - page {page}")
            r = client.get(
                "/search/issues",
                params={
                    "q": query,
                    "sort": "updated",
                    "order": "desc",
                    "per_page": min(100, limit - len(repo_paths_to_fetch)),
                    "page": page,
                },
            )
            r.raise_for_status()
            data = r.json()

            if not data.get("items"):
                break

            for pr in data["items"]:
                repo_url = pr.get("repository_url", "")
                if not repo_url:
                    continue

                # Extract owner/repo from the URL
                repo_path = repo_url.replace("https://api.github.com/repos/", "")
                if repo_path in seen_repos:
                    continue

                seen_repos.add(repo_path)
                owner, repo_name = repo_path.split("/", 1)

                # Skip if this is the user's own repository
                if owner.lower() == username.lower():
                    continue

                repo_paths_to_fetch.append(repo_path)

                if len(repo_paths_to_fetch) >= limit:
                    break

            page += 1
            if page > 10:  # Prevent infinite loops
                break

        # Now fetch repository details with better error handling
        logger.info(f"Fetching details for {len(repo_paths_to_fetch)} repositories")

        for repo_path in repo_paths_to_fetch:
            try:
                repo_r = client.get(f"/repos/{repo_path}")
                repo_r.raise_for_status()
                repo_data = repo_r.json()
                repos.append(repo_data)
            except Exception as e:
                logger.warning(f"Failed to fetch repo {repo_path}: {e}")
                continue  # Skip repos we can't access

    logger.info(f"Successfully fetched {len(repos)} contributed repositories")
    return repos


@lru_cache(maxsize=100)
def get_repo(owner: str, repo: str) -> Dict[str, Any]:
    with _client() as client:
        r = client.get(f"/repos/{owner}/{repo}")
        r.raise_for_status()
        return r.json()


def list_user_prs_in_repo(
    owner: str,
    repo: str,
    author: str,
    states: List[str],
    since: datetime,
    per_state_limit: int = 50,
) -> List[Dict[str, Any]]:
    """Get PRs by a specific user in a repository using GitHub search API for efficiency"""
    import logging

    logger = logging.getLogger(__name__)
    logger.info(f"Fetching PRs for {author} in {owner}/{repo}, states: {states}")

    results: List[Dict[str, Any]] = []

    with _client() as client:
        # Use GitHub search API to find user's PRs more efficiently
        for state in states:
            # Add the date range to the query for more efficient filtering
            date_query = f"created:>{since.strftime('%Y-%m-%d')}"

            if state == "draft":
                # Draft PRs are a subset of open PRs
                query = f"repo:{owner}/{repo} author:{author} is:pr is:open draft:true {date_query}"
            elif state == "open":
                # Explicitly exclude draft PRs from the 'open' category
                query = f"repo:{owner}/{repo} author:{author} is:pr is:open draft:false {date_query}"
            else:
                # For 'closed' or other states
                query = (
                    f"repo:{owner}/{repo} author:{author} is:pr is:{state} {date_query}"
                )

            page = 1
            fetched = 0
            consecutive_empty_pages = 0
            max_pages = 3  # Limit to reduce API calls

            while fetched < per_state_limit and page <= max_pages:
                logger.info(f"Searching PRs - {state} state, page {page}")

                try:
                    r = client.get(
                        "/search/issues",
                        params={
                            "q": query,
                            "sort": "created",
                            "order": "desc",
                            "per_page": min(50, per_state_limit - fetched),
                            "page": page,
                        },
                    )
                    r.raise_for_status()
                    data = r.json()

                    items = data.get("items", [])
                    if not items:
                        consecutive_empty_pages += 1
                        if consecutive_empty_pages >= 2:
                            logger.info(f"No more {state} PRs found, stopping search")
                            break
                    else:
                        consecutive_empty_pages = 0

                    page_results = 0
                    for pr in items:
                        # Verify the PR matches our criteria
                        if pr.get("user", {}).get("login") != author:
                            continue

                        # The date filtering is now handled by the API query
                        # created_at = datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
                        # if created_at < since:
                        #    continue

                        # Convert search result to PR format
                        pr_data = {
                            "number": pr["number"],
                            "title": pr["title"],
                            "user": pr["user"],
                            "created_at": pr["created_at"],
                            "updated_at": pr["updated_at"],
                            "closed_at": pr.get("closed_at"),
                            "state": pr["state"],
                            "html_url": pr["html_url"],
                            "body": pr.get("body", ""),
                            "draft": pr.get("draft", False),
                        }

                        results.append(pr_data)
                        fetched += 1
                        page_results += 1

                        if fetched >= per_state_limit:
                            break

                    logger.info(f"Found {page_results} {state} PRs on page {page}")

                except Exception as e:
                    logger.error(f"Error searching {state} PRs on page {page}: {e}")
                    break

                page += 1

    logger.info(f"Total PRs found for {author}: {len(results)}")
    return results


def get_pr_details(owner: str, repo: str, number: int) -> Dict[str, Any]:
    with _client() as client:
        r = client.get(f"/repos/{owner}/{repo}/pulls/{number}")
        r.raise_for_status()
        return r.json()


def get_pr_diff(owner: str, repo: str, number: int) -> str:
    headers = DEFAULT_HEADERS | {"Accept": "application/vnd.github.v3.diff"}
    with httpx.Client(base_url=GITHUB_API, headers=headers, timeout=20.0) as client:
        r = client.get(f"/repos/{owner}/{repo}/pulls/{number}")
        r.raise_for_status()
        return r.text


def get_pr_reviews(owner: str, repo: str, number: int) -> List[Dict[str, Any]]:
    with _client() as client:
        r = client.get(
            f"/repos/{owner}/{repo}/pulls/{number}/reviews", params={"per_page": 100}
        )
        r.raise_for_status()
        return r.json()


def search_issues_user_interacted(
    owner: str, repo: str, username: str, limit: int = 10
) -> List[Dict[str, Any]]:
    query = f"repo:{owner}/{repo} commenter:{username} is:issue"
    with _client() as client:
        r = client.get(
            "/search/issues",
            params={"q": query, "sort": "updated", "order": "desc", "per_page": limit},
        )
        r.raise_for_status()
        data = r.json()
        return data.get("items", [])


def get_issue_comments(owner: str, repo: str, number: int) -> List[Dict[str, Any]]:
    with _client() as client:
        r = client.get(
            f"/repos/{owner}/{repo}/issues/{number}/comments", params={"per_page": 100}
        )
        r.raise_for_status()
        return r.json()


def count_reviews_authored(
    owner: str, repo: str, username: str, since: datetime, sample_prs: int = 15
) -> int:
    """Count reviews authored by user - reduced sample size to minimize API calls"""
    import logging

    logger = logging.getLogger(__name__)
    logger.info(f"Counting reviews authored by {username} in {owner}/{repo}")

    count = 0
    checked = 0
    max_pages = 2  # Limit pages to reduce API calls

    with _client() as client:
        page = 1
        while checked < sample_prs and page <= max_pages:
            try:
                r = client.get(
                    f"/repos/{owner}/{repo}/pulls",
                    params={
                        "state": "closed",
                        "per_page": min(25, sample_prs - checked),
                        "page": page,
                        "sort": "updated",
                    },
                )
                r.raise_for_status()
                prs = r.json()

                if not prs:
                    logger.info("No more PRs found")
                    break

                for pr in prs[: sample_prs - checked]:  # Ensure we don't exceed limit
                    created_at = datetime.fromisoformat(
                        pr["created_at"].replace("Z", "+00:00")
                    )
                    if created_at < since:
                        continue

                    number = pr["number"]
                    try:
                        rr = client.get(
                            f"/repos/{owner}/{repo}/pulls/{number}/reviews",
                            params={"per_page": 100},
                        )
                        rr.raise_for_status()
                        reviews = rr.json()
                        pr_reviews = sum(
                            1
                            for rv in reviews
                            if rv.get("user", {}).get("login") == username
                        )
                        count += pr_reviews

                        if pr_reviews > 0:
                            logger.info(
                                f"Found {pr_reviews} reviews by {username} on PR #{number}"
                            )

                    except Exception as e:
                        logger.warning(f"Failed to get reviews for PR #{number}: {e}")

                    checked += 1
                    if checked >= sample_prs:
                        break

            except Exception as e:
                logger.error(f"Failed to get PRs page {page}: {e}")
                break

            page += 1

    logger.info(
        f"Total reviews authored by {username}: {count} (checked {checked} PRs)"
    )
    return count
