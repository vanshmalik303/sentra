"use client";

import { useRouter } from "next/navigation";
import { useEffect, useEffectEvent, useState } from "react";
import { getFileProblem, showFileSize } from "@/lib/apk-file";
import { scanFile } from "@/lib/upload";

export function UploadBox({ usesStorage }: { usesStorage: boolean }) {
  const [file, setFile] = useState<File | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const router = useRouter();

  function chooseFile(newFile: File | undefined) {
    if (!newFile) return;

    const newProblem = getFileProblem(newFile);
    setProblem(newProblem);
    setFile(newProblem ? null : newFile);
  }

  async function startScan() {
    if (!file) return;
    setProblem(null);
    setIsScanning(true);
    try {
      const response = await scanFile(file, usesStorage);
      const answer = await response.json();
      if (response.ok) {
        router.push(`/scans/${answer.id}`);
        return; // Keep showing "Scanning" until the report opens.
      }
      setProblem(answer.detail);
    } catch (error) {
      console.error(error);
      setProblem("The upload did not work. Check your connection and try again.");
    }
    setIsScanning(false);
  }

  function removeFile() {
    setFile(null);
    setProblem(null);
  }

  const dragOver = useEffectEvent((event: DragEvent) => {
    if (!event.dataTransfer?.types.includes("Files")) return; // Text or a link, not a file.
    event.preventDefault(); // Tells the browser that files can be dropped here.
    setIsDragging(!isScanning);
  });

  const dropFile = useEffectEvent((event: DragEvent) => {
    if (!event.dataTransfer?.types.includes("Files")) return;
    event.preventDefault(); // Stops the browser from opening the file.
    setIsDragging(false);
    if (!isScanning) chooseFile(event.dataTransfer.files[0]);
  });

  const dragLeave = useEffectEvent((event: DragEvent) => {
    if (!event.relatedTarget) setIsDragging(false); // The file left the window.
  });

  // We listen on the whole window, so a file that misses the box still works.
  useEffect(() => {
    const listeners = new AbortController();
    const { signal } = listeners;
    window.addEventListener("dragover", (event) => dragOver(event), { signal });
    window.addEventListener("drop", (event) => dropFile(event), { signal });
    window.addEventListener("dragleave", (event) => dragLeave(event), { signal });
    return () => listeners.abort();
  }, []);

  return (
    // aria-live makes screen readers read out the changes in this box.
    <div
      aria-live="polite"
      className={`max-w-2xl rounded-xl ${isDragging ? "outline-2 outline-offset-4 outline-accent" : ""}`}
    >
      {file ? (
        <ChosenFile file={file} isScanning={isScanning} onRemove={removeFile} onScan={startScan} />
      ) : (
        <label className="flex cursor-pointer flex-col items-center rounded-xl border-2 border-dashed border-line bg-card px-6 py-14 text-center hover:border-accent has-focus-visible:border-accent">
          <span className="text-lg font-semibold">Drop your APK anywhere on this page</span>
          <span className="mt-1 text-sm text-muted">One .apk file, up to 50 MB</span>
          <span className="mt-6 rounded-lg bg-accent px-5 py-2.5 text-sm font-semibold text-page">
            Choose a file
          </span>
          <input
            type="file"
            accept=".apk"
            className="sr-only"
            onChange={(event) => chooseFile(event.target.files?.[0])}
          />
        </label>
      )}

      {problem && <p className="mt-3 text-sm font-medium text-danger">{problem}</p>}
    </div>
  );
}

type ChosenFileProps = {
  file: File;
  isScanning: boolean;
  onRemove: () => void;
  onScan: () => void;
};

function ChosenFile({ file, isScanning, onRemove, onScan }: ChosenFileProps) {
  return (
    <div className="rounded-xl border border-line bg-card p-6">
      <div className="flex items-center justify-between gap-4">
        <div className="min-w-0">
          <p className="truncate font-semibold">{file.name}</p>
          <p className="text-sm text-muted">{showFileSize(file.size)}</p>
        </div>
        {!isScanning && (
          <button
            type="button"
            onClick={onRemove}
            className="cursor-pointer rounded-md px-3 py-2 text-sm font-medium text-muted hover:text-text"
          >
            Remove
          </button>
        )}
      </div>

      <button
        type="button"
        onClick={onScan}
        disabled={isScanning}
        className="mt-6 w-full cursor-pointer rounded-lg bg-accent px-5 py-2.5 text-sm font-semibold text-page disabled:cursor-wait disabled:bg-line disabled:text-muted"
      >
        {isScanning ? "Scanning..." : "Start scan"}
      </button>
      <p className="mt-2 text-center text-sm text-muted">
        We delete your file after the scan and keep only the report.
      </p>
    </div>
  );
}
