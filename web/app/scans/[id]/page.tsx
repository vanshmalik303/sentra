import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ReportView } from "@/components/ReportView";
import { sampleReport } from "@/lib/sample-report";

export const metadata: Metadata = { title: "Report | Sentra" };

export default async function ReportPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;

  // Only the sample exists until we connect the backend (task 17).
  if (id !== "sample") notFound();

  return (
    <>
      <p className="mb-6 rounded-lg border border-line bg-card px-4 py-3 text-sm">
        <strong>This is a sample.</strong> Demo Shop is a made-up app, not a real scan.
      </p>
      <ReportView report={sampleReport} />
    </>
  );
}
