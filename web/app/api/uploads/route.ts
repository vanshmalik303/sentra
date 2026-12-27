import { generateClientTokenFromReadWriteToken } from "@vercel/blob/client";
import { askBackend, getVisitorIp, scannerIsDown } from "@/lib/api";
import { MAX_SIZE } from "@/lib/apk-file";
import { STORAGE_TYPE } from "@/lib/upload";

const TEN_MINUTES = 10 * 60 * 1000;

// Only used online. Gives the browser permission to put one APK in Vercel Blob.
export async function POST(request: Request) {
  let response: Response;
  try {
    response = await askBackend("/uploads", "", { method: "POST", headers: getVisitorIp(request) });
  } catch (error) {
    return scannerIsDown(error);
  }
  if (!response.ok) return Response.json(await response.json(), { status: response.status });

  const pathname = `uploads/${crypto.randomUUID()}.apk`;
  const token = await generateClientTokenFromReadWriteToken({
    pathname,
    maximumSizeInBytes: MAX_SIZE,
    allowedContentTypes: [STORAGE_TYPE],
    validUntil: Date.now() + TEN_MINUTES,
    ttlDays: 1, // The scanner deletes the file. This also removes files that were never scanned.
  });
  return Response.json({ pathname, token });
}
