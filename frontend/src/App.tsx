import { useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { UserInput } from "./components/UserInput";
import { RepoSelect } from "./components/RepoSelect";
import { Dashboard } from "./components/Dashboard";
import { useRepos, useRepoAnalysis } from "./hooks/useGithubAnalysis";
import { Github, AlertCircle } from "lucide-react";
import { Card, CardContent } from "./components/ui/card";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function AppContent() {
  const [username, setUsername] = useState("");
  const [selectedRepo, setSelectedRepo] = useState("");

  const { data: repos, isLoading: reposLoading, error: reposError } = useRepos(username);

  const { data: analysis, isLoading: analysisLoading, error: analysisError } = useRepoAnalysis(username, selectedRepo);

  const handleUsernameSubmit = (newUsername: string) => {
    setUsername(newUsername);
    setSelectedRepo(""); // Reset selected repo when username changes
  };

  const handleRepoSelect = (repo: string) => {
    setSelectedRepo(repo);
  };

  const renderError = (error: Error, context: string) => (
    <Card className="w-full max-w-2xl mx-auto border-red-200 bg-red-50">
      <CardContent className="p-6">
        <div className="flex items-center gap-2 text-red-800">
          <AlertCircle className="h-5 w-5" />
          <h3 className="font-semibold">Error loading {context}</h3>
        </div>
        <p className="text-red-700 mt-2 text-sm">{error.message || `Failed to load ${context}. Please try again.`}</p>
      </CardContent>
    </Card>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Github className="h-8 w-8 text-gray-800" />
            <h1 className="text-4xl font-bold text-gray-900">GitHub Contribution Tracker</h1>
          </div>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Analyze and track your contributions to any GitHub repository. Get insights on code quality, contribution
            patterns, and areas for improvement.
          </p>
        </div>

        {/* Main Content */}
        <div className="space-y-8">
          {/* Step 1: Username Input */}
          <UserInput onSubmit={handleUsernameSubmit} isLoading={reposLoading} />

          {/* Step 2: Repository Selection */}
          {username && (
            <>
              {reposError && renderError(reposError, "contributed repositories")}

              {repos && repos.length > 0 && (
                <RepoSelect repos={repos} onSelect={handleRepoSelect} isLoading={reposLoading} />
              )}

              {repos && repos.length === 0 && !reposLoading && (
                <Card className="w-full max-w-2xl mx-auto">
                  <CardContent className="p-6 text-center">
                    <p className="text-gray-600">
                      No contributed repositories found for user "{username}". Make sure the user has made contributions
                      to public repositories.
                    </p>
                  </CardContent>
                </Card>
              )}
            </>
          )}

          {/* Step 3: Analysis Dashboard */}
          {selectedRepo && (
            <>
              {analysisError && renderError(analysisError, "analysis")}

              {analysisLoading && (
                <div className="text-center py-8">
                  <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                  <p className="mt-4 text-gray-600">Analyzing contributions... This may take a moment.</p>
                </div>
              )}

              {analysis && !analysisLoading && <Dashboard analysis={analysis} />}
            </>
          )}
        </div>

        {/* Footer */}
        <div className="mt-16 text-center text-gray-500 text-sm">
          <p>Built with React, TypeScript, and Tailwind CSS. Powered by GitHub API and Gemini AI.</p>
        </div>
      </div>
    </div>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
    </QueryClientProvider>
  );
}

export default App;
