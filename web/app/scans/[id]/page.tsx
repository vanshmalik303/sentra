import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { DeleteButton } from "@/components/DeleteButton";
import { ReportView } from "@/components/ReportView";
import { getReport } from "@/lib/api";

export const metadata: Metadata = { title: "Report | Sentra" };

export default async function ReportPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const report = await getReport(id);

  if (!report) notFound();

  return (
    <>
      {id === "sample" && (
        <p className="mb-6 rounded-2xl border border-line bg-card px-4 py-3 text-sm">
          <strong>This is a sample.</strong> Demo Shop is a made-up app, not a real scan.
        </p>
      )}
      <ReportView report={report} />
      {id !== "sample" && <DeleteButton id={id} />}
    </>
  );
}
