export type Severity = "critical" | "high" | "medium" | "low" | "info";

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

export function getScoreLabel(score: number) {
  if (score >= 80) return "Good";
  if (score >= 50) return "Needs work";
  return "Poor";
}
