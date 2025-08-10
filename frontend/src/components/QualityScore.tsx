import React from "react";
import { Progress } from "./ui/progress";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";

interface QualityScoreProps {
  title: string;
  score?: number;
  maxScore?: number;
  description?: string;
}

export const QualityScore: React.FC<QualityScoreProps> = ({ title, score, maxScore = 10, description }) => {
  const percentage = score ? (score / maxScore) * 100 : 0;

  const getScoreColor = (score: number) => {
    if (score >= 8) return "text-green-600";
    if (score >= 6) return "text-yellow-600";
    return "text-red-600";
  };

  const getProgressColor = (score: number) => {
    if (score >= 8) return "bg-green-500";
    if (score >= 6) return "bg-yellow-500";
    return "bg-red-500";
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">{title}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium">Score</span>
          <span className={`text-2xl font-bold ${score ? getScoreColor(score) : "text-gray-400"}`}>
            {score ? `${score.toFixed(1)}/${maxScore}` : "N/A"}
          </span>
        </div>

        <div className="space-y-2">
          <Progress value={percentage} className="h-3" />
          <div className="flex justify-between text-xs text-muted-foreground">
            <span>Poor</span>
            <span>Good</span>
            <span>Excellent</span>
          </div>
        </div>

        {description && <p className="text-sm text-muted-foreground">{description}</p>}
      </CardContent>
    </Card>
  );
};
