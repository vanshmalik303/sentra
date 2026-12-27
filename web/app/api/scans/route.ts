import { cookies } from "next/headers";
import { askBackend, getOwner, getVisitorIp, OWNER_COOKIE, scannerIsDown } from "@/lib/api";

const ONE_YEAR = 60 * 60 * 24 * 365;

// The browser sends the APK here, or its name in Vercel Blob. We pass it on without keeping it.
export async function POST(request: Request) {
  const owner = (await getOwner()) ?? crypto.randomUUID();
  const isInStorage = request.headers.get("content-type") === "application/json";

  let response: Response;
  try {
    response = await askBackend(isInStorage ? "/scans/from-upload" : "/scans", owner, {
      method: "POST",
      headers: isInStorage ? { "Content-Type": "application/json" } : getVisitorIp(request),
      body: request.body,
      duplex: "half", // Needed to send a file on while it is still arriving.
    } as RequestInit);
  } catch (error) {
    return scannerIsDown(error);
  }

  if (response.ok) {
    (await cookies()).set(OWNER_COOKIE, owner, {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
      maxAge: ONE_YEAR,
    });
  }
  return Response.json(await response.json(), { status: response.status });
}
