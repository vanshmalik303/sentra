import { cookies } from "next/headers";
import type { Report, Scan } from "./report";
import { sampleReport } from "./sample-report";

// Every page gets its data from this file. It runs only on the server.
const BACKEND = (process.env.BACKEND_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

// There are no accounts. A secret cookie remembers which reports belong to this browser.
export const OWNER_COOKIE = "sentra-owner";

export async function askBackend(path: string, owner: string, options?: RequestInit) {
  return fetch(BACKEND + path, {
    ...options,
    cache: "no-store",
    headers: { ...options?.headers, "X-Owner": owner },
  });
}

// Vercel adds this address. The scan limit uses it. On your own computer there is none.
export function getVisitorIp(request: Request): Record<string, string> {
  const ip = request.headers.get("x-real-ip");
  return ip ? { "X-Visitor-IP": ip } : {};
}

export function scannerIsDown(error: unknown) {
  console.error(error);
  return Response.json({ detail: "The scanner is not available. Please try again later." }, { status: 503 });
}

export async function getOwner() {
  return (await cookies()).get(OWNER_COOKIE)?.value;
}

export async function getScans(): Promise<Scan[]> {
  const owner = await getOwner();
  if (!owner) return [];

  const response = await askBackend("/scans", owner);
  if (!response.ok) throw new Error(`The backend answered ${response.status}`);
  return response.json();
}

export async function getReport(id: string): Promise<Report | null> {
  if (id === "sample") return sampleReport;

  const owner = await getOwner();
  if (!owner) return null;

  const response = await askBackend(`/scans/${encodeURIComponent(id)}`, owner);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`The backend answered ${response.status}`);
  return response.json();
}
