"""Runs a scan in its own process, so a harmful APK cannot freeze the API or fill the memory.

This file is both sides: the API calls scan_safely(), which starts this same file as the new process.
"""

import json
import os
import resource
import subprocess
import sys
import threading
import time
from pathlib import Path

from scanner.open_apk import BadApkError
from scanner.report import scan_apk

ONE_MB = 1024 * 1024
MAX_MEMORY = 1024 * ONE_MB
MAX_SECONDS = 60
OUT_OF_MEMORY = 77  # Our own exit code, so we can tell this problem from a crash.

# More scans than this at once wait for their turn. Vercel gives us 2 GB, which is enough for one.
free_places = threading.BoundedSemaphore(1 if os.environ.get("VERCEL") else 2)


def scan_safely(path):
    command = [sys.executable, "-m", "scanner.safe_scan", path, str(MAX_MEMORY)]
    with free_places:
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                timeout=MAX_SECONDS,
                cwd=Path(__file__).parent.parent,
                # Vercel keeps the installed packages in its own place, so we tell the new process where.
                env={**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, sys.path))},
            )
        except subprocess.TimeoutExpired as error:
            raise BadApkError("This APK takes too long to scan.") from error

    if result.returncode == OUT_OF_MEMORY:
        raise BadApkError("This APK needs too much memory to scan.")
    if result.returncode != 0:
        print(result.stderr.decode(errors="replace"), file=sys.stderr)  # For us, not for the user.
        raise BadApkError("Something in this APK stopped the scan.")

    answer = json.loads(result.stdout)
    if "error" in answer:
        raise BadApkError(answer["error"])
    return answer["report"]


def stop_if_memory_is_full(max_memory):
    unit = 1 if sys.platform == "darwin" else 1024  # macOS counts in bytes and Linux in KB.
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * unit >= max_memory:  # The most it ever used.
        os._exit(OUT_OF_MEMORY)


def watch_memory(max_memory):
    while True:
        stop_if_memory_is_full(max_memory)
        time.sleep(0.05)


def main():
    path, max_memory = sys.argv[1], int(sys.argv[2])
    threading.Thread(target=watch_memory, args=[max_memory], daemon=True).start()
    try:
        answer = {"report": scan_apk(path)}
    except BadApkError as error:
        answer = {"error": str(error)}
    stop_if_memory_is_full(max_memory)  # A fast scan can end before the watcher looks again.
    print(json.dumps(answer))


if __name__ == "__main__":
    main()
