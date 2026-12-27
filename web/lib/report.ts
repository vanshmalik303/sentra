export type Severity = "critical" | "high" | "medium" | "low" | "info";

export const severityColors = {
  critical: "text-danger",
  high: "text-high",
  medium: "text-medium",
  low: "text-low",
  info: "text-muted",
};

export type Finding = {
  id: string;
  title: string;
  severity: Severity;
  affectedPart: string;
  proof: string;
  whyItMatters: string;
  howToFix: string;
  owaspGroup: string;
};

export type Report = {
  appName: string;
  packageName: string;
  version: string;
  scannedAt: string;
  score: number; // From 0 to 100. Higher is safer.
  findings: Finding[];
};

// One row in the My scans list.
export type Scan = {
  id: string;
  appName: string;
  version: string;
  scannedAt: string;
  score: number;
};

export function getScoreLabel(score: number) {
  if (score >= 80) return "Good";
  if (score >= 50) return "Needs work";
  return "Poor";
}

export function showDate(date: string) {
  return new Date(date).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
}
