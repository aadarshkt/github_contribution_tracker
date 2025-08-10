import { useQuery } from "@tanstack/react-query";
import { getUserRepos, getUserContributedRepos, getRepoAnalysis } from "../api";
import type { RepoSummary, AnalysisResponse } from "../types/analysis.js";

export const useRepos = (username: string) => {
  return useQuery<RepoSummary[], Error>({
    queryKey: ["contributed-repos", username],
    queryFn: () => getUserContributedRepos(username),
    enabled: !!username && username.length > 0,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

export const useOwnedRepos = (username: string) => {
  return useQuery<RepoSummary[], Error>({
    queryKey: ["owned-repos", username],
    queryFn: () => getUserRepos(username),
    enabled: !!username && username.length > 0,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

export const useRepoAnalysis = (
  username: string,
  repo: string,
  params?: {
    time_range_days?: number;
    include_open?: boolean;
    include_draft?: boolean;
  }
) => {
  return useQuery<AnalysisResponse, Error>({
    queryKey: ["analysis", username, repo, params],
    queryFn: () => getRepoAnalysis(username, repo, params),
    enabled: !!username && !!repo,
    staleTime: 2 * 60 * 1000, // 2 minutes
    retry: 1,
    refetchOnWindowFocus: false, // Prevent unnecessary refetches
    gcTime: 10 * 60 * 1000, // Keep data for 10 minutes in cache
  });
};
