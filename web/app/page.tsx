import Link from "next/link";
import { UploadBox } from "@/components/UploadBox";

export default function HomePage() {
  return (
    <>
      <h1 className="max-w-2xl text-3xl font-bold tracking-tight sm:text-5xl">
        Find security problems before you release.
      </h1>
      <p className="mt-4 mb-10 max-w-xl text-muted sm:text-lg">
        Sentra checks your Android app and explains how to fix each problem it finds.
      </p>

      <UploadBox usesStorage={Boolean(process.env.BLOB_READ_WRITE_TOKEN)} />

      <p className="mt-4 text-sm text-muted">
        Only use apps that you own or have permission to test.
      </p>
      <Link
        href="/scans/sample"
        className="mt-8 inline-block font-medium text-accent underline underline-offset-4"
      >
        See a sample report
      </Link>
    </>
  );
}
