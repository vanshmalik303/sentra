import { cookies } from "next/headers";
import { askBackend, getOwner, OWNER_COOKIE } from "@/lib/api";

const ONE_YEAR = 60 * 60 * 24 * 365;

// The browser sends the APK here, and we pass it on to the backend without keeping it.
export async function POST(request: Request) {
  const owner = (await getOwner()) ?? crypto.randomUUID();

  const visitorIp = request.headers.get("x-real-ip"); // Railway adds this. The scan limit uses it.

  let response: Response;
  try {
    response = await askBackend("/scans", owner, {
      method: "POST",
      headers: visitorIp ? { "X-Visitor-IP": visitorIp } : undefined,
      body: request.body,
      duplex: "half", // Needed to send a file on while it is still arriving.
    } as RequestInit);
  } catch (error) {
    console.error(error);
    return Response.json({ detail: "The scanner is not available. Please try again later." }, { status: 503 });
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
