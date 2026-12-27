import type { Metadata } from "next";
import { ScansList } from "@/components/ScansList";
import { getScans } from "@/lib/api";

export const metadata: Metadata = { title: "My scans | Sentra" };

export default async function ScansPage() {
  const scans = await getScans();

  return (
    <>
      <h1 className="text-3xl font-bold tracking-tight">My scans</h1>
      <ScansList scans={scans} />
    </>
  );
}
