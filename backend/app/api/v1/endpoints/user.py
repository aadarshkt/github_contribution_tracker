from fastapi import APIRouter, HTTPException
from typing import List

from app.api.v1.models import RepoSummary
from app.services import github_service

router = APIRouter()


@router.get("/user/{username}/repos", response_model=List[RepoSummary])
async def get_user_repos(username: str):
    """Get list of repositories owned by the user"""
    import asyncio
    import logging
    
    logger = logging.getLogger(__name__)
    logger.info(f"GET /user/{username}/repos - Request received")
    
    try:
        repos_data = await asyncio.to_thread(github_service.get_user_repos, username)
        repos = []
        for repo in repos_data:
            repos.append(RepoSummary(
                name=repo["name"],
                full_name=repo["full_name"],
                description=repo.get("description"),
                stars=repo["stargazers_count"],
                fork=repo["fork"]
            ))
        logger.info(f"GET /user/{username}/repos - Returning {len(repos)} repositories")
        return repos
    except Exception as e:
        logger.error(f"GET /user/{username}/repos - Error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to fetch repositories: {str(e)}")


@router.get("/user/{username}/contributed-repos", response_model=List[RepoSummary])
async def get_user_contributed_repos(username: str):
    """Get list of upstream repositories where the user has made contributions"""
    import asyncio
    import logging
    
    logger = logging.getLogger(__name__)
    logger.info(f"GET /user/{username}/contributed-repos - Request received")
    
    try:
        repos_data = await asyncio.to_thread(github_service.get_user_contributed_repos, username)
        repos = []
        for repo in repos_data:
            repos.append(RepoSummary(
                name=repo["name"],
                full_name=repo["full_name"],
                description=repo.get("description"),
                stars=repo["stargazers_count"],
                fork=repo["fork"],
                forks_count=repo.get("forks_count"),
                language=repo.get("language"),
                open_issues_count=repo.get("open_issues_count"),
                created_at=repo.get("created_at"),
                updated_at=repo.get("updated_at"),
                size=repo.get("size"),
                default_branch=repo.get("default_branch")
            ))
        logger.info(f"GET /user/{username}/contributed-repos - Returning {len(repos)} repositories")
        return repos
    except Exception as e:
        logger.error(f"GET /user/{username}/contributed-repos - Error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Failed to fetch contributed repositories: {str(e)}")
