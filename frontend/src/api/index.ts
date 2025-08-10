import axios from "axios";
import type { RepoSummary, AnalysisResponse } from "../types/analysis.js";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for analysis
});

// Add request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error("Request Error:", error);
    return Promise.reject(error);
  }
);

// Add response interceptor for error handling and logging
api.interceptors.response.use(
  (response) => {
    console.log(
      `✅ API Response: ${response.config.method?.toUpperCase()} ${response.config.url} - ${response.status}`
    );
    return response;
  },
  (error) => {
    console.error("❌ API Error:", error.response?.status, error.message);
    if (error.code === "ECONNABORTED") {
      console.error("Request timed out - check backend is running on", API_BASE_URL);
    }
    return Promise.reject(error);
  }
);

export const getUserRepos = async (username: string): Promise<RepoSummary[]> => {
  const response = await api.get(`/api/v1/user/${username}/repos`);
  return response.data;
};

export const getUserContributedRepos = async (username: string): Promise<RepoSummary[]> => {
  const response = await api.get(`/api/v1/user/${username}/contributed-repos`);
  return response.data;
};

export const getRepoAnalysis = async (
  username: string,
  repo: string,
  params?: {
    time_range_days?: number;
    include_open?: boolean;
    include_draft?: boolean;
  }
): Promise<AnalysisResponse> => {
  // Use query parameter for repo to handle owner/repo format properly
  const queryParams = {
    repo,
    ...params,
  };
  const response = await api.get(`/api/v1/analysis/${username}`, {
    params: queryParams,
  });
  return response.data;
};

export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await api.get("/health");
  return response.data;
};

export default api;
