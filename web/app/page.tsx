import { SamplePhone } from "@/components/SamplePhone";
import { UploadBox } from "@/components/UploadBox";

const checks = [
  "Debug mode",
  "Unencrypted HTTP",
  "Open parts",
  "Passwords and API keys",
  "App signature",
  "Backups",
  "Old Android versions",
  "Permissions",
];

export default function HomePage() {
  return (
    <>
      <div className="grid items-center gap-14 lg:grid-cols-[minmax(0,1fr)_18rem] lg:gap-20">
        <div>
          <h1 className="text-4xl leading-[1.08] font-bold text-balance sm:text-5xl">
            Find security problems before you release.
          </h1>
          <p className="mt-5 mb-9 max-w-xl text-lg text-pretty text-muted">
            Sentra checks your Android app and explains how to fix each problem it finds.
          </p>

          <UploadBox usesStorage={Boolean(process.env.BLOB_READ_WRITE_TOKEN)} />

          <p className="mt-4 text-sm text-muted">
            Only use apps that you own or have permission to test.
          </p>
        </div>

        <SamplePhone />
      </div>

      <section className="mt-16 border-t border-line pt-10 sm:mt-24">
        <h2 className="text-2xl font-bold">What Sentra checks</h2>
        <ul className="mt-5 flex flex-wrap gap-2.5">
          {checks.map((check) => (
            <li key={check} className="rounded-full border border-line bg-card px-4 py-2 font-medium">
              {check}
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
