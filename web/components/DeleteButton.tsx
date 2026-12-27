"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export function DeleteButton({ id }: { id: string }) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [hasFailed, setHasFailed] = useState(false);
  const router = useRouter();

  async function deleteReport() {
    if (!window.confirm("Delete this report? You cannot undo this.")) return;

    setHasFailed(false);
    setIsDeleting(true);
    const response = await fetch(`/api/scans/${id}`, { method: "DELETE" }).catch(() => null);

    // 404 means it is already gone, for example deleted in another tab.
    if (response?.ok || response?.status === 404) {
      router.push("/scans");
      return;
    }
    setHasFailed(true);
    setIsDeleting(false);
  }

  return (
    <div className="mt-8">
      <button
        type="button"
        onClick={deleteReport}
        disabled={isDeleting}
        className="cursor-pointer rounded-full border border-line bg-card px-5 py-2.5 text-sm font-semibold text-danger disabled:cursor-wait disabled:text-muted"
      >
        {isDeleting ? "Deleting..." : "Delete report"}
      </button>
      {hasFailed && (
        <p role="alert" className="mt-3 text-sm font-medium text-danger">
          The report was not deleted. Please try again.
        </p>
      )}
    </div>
  );
}
