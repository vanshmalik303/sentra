"use client";

import { useState } from "react";
import { getFileProblem, showFileSize } from "@/lib/apk-file";

export function UploadBox() {
  const [file, setFile] = useState<File | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  function chooseFile(newFile: File | undefined) {
    if (!newFile) return;

    const newProblem = getFileProblem(newFile);
    setProblem(newProblem);
    setFile(newProblem ? null : newFile);
  }

  function dropFile(event: React.DragEvent) {
    event.preventDefault(); // Stops the browser from opening the file.
    setIsDragging(false);
    chooseFile(event.dataTransfer.files[0]);
  }

  function dragOver(event: React.DragEvent) {
    event.preventDefault(); // Tells the browser that files can be dropped here.
    setIsDragging(true);
  }

  return (
    // aria-live makes screen readers read out the changes in this box.
    <div aria-live="polite" className="max-w-2xl">
      {file ? (
        <ChosenFile file={file} onRemove={() => setFile(null)} />
      ) : (
        <label
          onDrop={dropFile}
          onDragOver={dragOver}
          onDragLeave={() => setIsDragging(false)}
          className={`flex cursor-pointer flex-col items-center rounded-xl border-2 border-dashed bg-card px-6 py-14 text-center hover:border-accent has-focus-visible:border-accent ${
            isDragging ? "border-accent" : "border-line"
          }`}
        >
          <span className="text-lg font-semibold">Drop your APK here</span>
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

function ChosenFile({ file, onRemove }: { file: File; onRemove: () => void }) {
  return (
    <div className="rounded-xl border border-line bg-card p-6">
      <div className="flex items-center justify-between gap-4">
        <div className="min-w-0">
          <p className="truncate font-semibold">{file.name}</p>
          <p className="text-sm text-muted">{showFileSize(file.size)}</p>
        </div>
        <button
          type="button"
          onClick={onRemove}
          className="cursor-pointer rounded-md px-3 py-2 text-sm font-medium text-muted hover:text-text"
        >
          Remove
        </button>
      </div>

      {/* The button starts working when we connect the backend (task 17). */}
      <button
        type="button"
        disabled
        className="mt-6 w-full cursor-not-allowed rounded-lg bg-line px-5 py-2.5 text-sm font-semibold text-muted"
      >
        Start scan
      </button>
      <p className="mt-2 text-center text-sm text-muted">
        Scanning is not ready yet. Your file has not been uploaded.
      </p>
    </div>
  );
}
