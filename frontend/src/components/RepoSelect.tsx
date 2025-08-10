import React from "react";
import { GitBranch, Star, GitFork, Code, AlertCircle, Calendar } from "lucide-react";
import { Select } from "./ui/select";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import type { RepoSummary } from "../types/analysis.js";

interface RepoSelectProps {
  repos: RepoSummary[];
  onSelect: (repo: string) => void;
  isLoading?: boolean;
}

export const RepoSelect: React.FC<RepoSelectProps> = ({ repos, onSelect, isLoading }) => {
  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const selectedRepo = e.target.value;
    if (selectedRepo) {
      onSelect(selectedRepo);
    }
  };

  if (isLoading) {
    return (
      <Card className="w-full max-w-2xl mx-auto">
        <CardContent className="p-6">
          <div className="animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
            <div className="h-10 bg-gray-200 rounded"></div>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <GitBranch className="h-5 w-5" />
          Select Upstream Repository
        </CardTitle>
        <p className="text-sm text-gray-600">Choose from repositories you've contributed to</p>
      </CardHeader>
      <CardContent>
        <Select onChange={handleChange} defaultValue="">
          <option value="" disabled>
            Choose a repository...
          </option>
          {repos.map((repo) => (
            <option key={repo.full_name} value={repo.full_name}>
              {repo.name} {repo.fork && "(Fork)"}
            </option>
          ))}
        </Select>

        {repos.length > 0 && (
          <div className="mt-4 space-y-3 max-h-96 overflow-y-auto">
            {repos.slice(0, 15).map((repo) => (
              <div key={repo.full_name} className="p-3 border rounded-lg hover:bg-gray-50 transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <div className="font-medium text-gray-900">{repo.name}</div>
                      {repo.fork && (
                        <span className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded-full">
                          <GitFork className="h-3 w-3" />
                          Fork
                        </span>
                      )}
                      {repo.language && (
                        <span className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-green-100 text-green-700 rounded-full">
                          <Code className="h-3 w-3" />
                          {repo.language}
                        </span>
                      )}
                    </div>
                    {repo.description && (
                      <div className="text-sm text-gray-600 mb-2 line-clamp-2">{repo.description}</div>
                    )}
                    <div className="flex items-center gap-4 text-xs text-gray-500">
                      <div className="flex items-center gap-1">
                        <Star className="h-3 w-3" />
                        {repo.stars?.toLocaleString() || 0}
                      </div>
                      {repo.forks_count !== undefined && (
                        <div className="flex items-center gap-1">
                          <GitFork className="h-3 w-3" />
                          {repo.forks_count?.toLocaleString() || 0}
                        </div>
                      )}
                      {repo.open_issues_count !== undefined && (
                        <div className="flex items-center gap-1">
                          <AlertCircle className="h-3 w-3" />
                          {repo.open_issues_count?.toLocaleString() || 0} issues
                        </div>
                      )}
                      {repo.updated_at && (
                        <div className="flex items-center gap-1">
                          <Calendar className="h-3 w-3" />
                          Updated {new Date(repo.updated_at).toLocaleDateString()}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
};
