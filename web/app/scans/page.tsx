import type { Metadata } from "next";

export const metadata: Metadata = { title: "My scans | Sentra" };

export default function ScansPage() {
  return (
    <>
      <h1 className="text-3xl font-bold tracking-tight">My scans</h1>
      <p className="mt-4 text-muted">You have no scans yet.</p>
    </>
  );
}
