import { UploadBox } from "@/components/UploadBox";

export default function HomePage() {
  return (
    <>
      <h1 className="max-w-2xl text-3xl font-bold tracking-tight sm:text-5xl">
        Find security problems before you release.
      </h1>
      <p className="mt-4 mb-10 max-w-xl text-muted sm:text-lg">
        Sentra will check your Android app and explain how to fix each problem it finds.
      </p>

      <UploadBox />

      <p className="mt-4 text-sm text-muted">
        Only use apps that you own or have permission to test.
      </p>
    </>
  );
}
