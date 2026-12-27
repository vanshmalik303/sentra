import { put } from "@vercel/blob/client";

export const STORAGE_TYPE = "application/octet-stream";

// Sends the APK to the scanner and returns the answer of the website.
// Vercel does not allow big requests, so online the file goes through Vercel Blob.
export async function scanFile(file: File, usesStorage: boolean) {
  if (!usesStorage) return fetch("/api/scans", { method: "POST", body: file });

  const permission = await fetch("/api/uploads", { method: "POST" });
  if (!permission.ok) return permission;

  const { pathname, token } = await permission.json();
  await put(pathname, file, { access: "private", token, contentType: STORAGE_TYPE });
  return fetch("/api/scans", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pathname }),
  });
}
