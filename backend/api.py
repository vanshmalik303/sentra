"""The API that the website talks to.  Run it with: uvicorn api:app"""

import tempfile

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from scanner.open_apk import BadApkError
from scanner.safe_scan import scan_safely

MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # The website checks the same limit in web/lib/apk-file.ts.

app = FastAPI(title="Sentra")


@app.post("/scans")
async def create_scan(request: Request):
    """The request body is the APK file itself."""
    with tempfile.NamedTemporaryFile(suffix=".apk") as file:  # Deleted at the end, even after an error.
        size = 0
        async for part in request.stream():
            size += len(part)
            if size > MAX_UPLOAD_SIZE:
                raise HTTPException(413, "This file is too big. The limit is 50 MB.")
            file.write(part)
        file.flush()

        try:
            return await run_in_threadpool(scan_safely, file.name)
        except BadApkError as error:
            raise HTTPException(422, str(error)) from error
