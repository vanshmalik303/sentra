import type { Report, Scan } from "./report";
import { sampleReport } from "./sample-report";

// Every page gets its data from this file.
// For now it returns only the sample. Task 17 makes it ask the backend instead.

export async function getScans(): Promise<Scan[]> {
  return [{ id: "sample", ...sampleReport }];
}

export async function getReport(id: string): Promise<Report | null> {
  return id === "sample" ? sampleReport : null;
}
