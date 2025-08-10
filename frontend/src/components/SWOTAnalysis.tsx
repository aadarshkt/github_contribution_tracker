import React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import { CheckCircle, AlertCircle, TrendingUp, AlertTriangle } from "lucide-react";
import type { SWOT } from "../types/analysis.js";

interface SWOTAnalysisProps {
  swot?: SWOT;
}

export const SWOTAnalysis: React.FC<SWOTAnalysisProps> = ({ swot }) => {
  if (!swot) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>SWOT Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground">No SWOT analysis available</p>
        </CardContent>
      </Card>
    );
  }

  const sections = [
    {
      title: "Strengths",
      items: swot.strengths,
      icon: CheckCircle,
      color: "text-green-600",
      bgColor: "bg-green-50",
      borderColor: "border-green-200",
    },
    {
      title: "Weaknesses",
      items: swot.weaknesses,
      icon: AlertCircle,
      color: "text-red-600",
      bgColor: "bg-red-50",
      borderColor: "border-red-200",
    },
    {
      title: "Opportunities",
      items: swot.opportunities,
      icon: TrendingUp,
      color: "text-blue-600",
      bgColor: "bg-blue-50",
      borderColor: "border-blue-200",
    },
    {
      title: "Threats",
      items: swot.threats,
      icon: AlertTriangle,
      color: "text-orange-600",
      bgColor: "bg-orange-50",
      borderColor: "border-orange-200",
    },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>SWOT Analysis</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {sections.map((section) => {
            const Icon = section.icon;
            return (
              <div key={section.title} className={`p-4 rounded-lg border ${section.bgColor} ${section.borderColor}`}>
                <div className={`flex items-center gap-2 mb-3 ${section.color}`}>
                  <Icon className="h-5 w-5" />
                  <h3 className="font-semibold">{section.title}</h3>
                </div>
                {section.items.length > 0 ? (
                  <ul className="space-y-1">
                    {section.items.map((item, index) => (
                      <li key={index} className="text-sm text-gray-700">
                        • {item}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-gray-500">No items identified</p>
                )}
              </div>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
};
