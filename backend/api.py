"""The API that the website talks to.  Run it with: uvicorn api:app

Only the website should be able to reach this API. It tells us who the visitor is in the
X-Owner and X-Visitor-IP headers, and we trust it.
"""

import tempfile
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

import database
import scan_limit
from scanner.open_apk import BadApkError
from scanner.safe_scan import scan_safely

MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # The website checks the same limit in web/lib/apk-file.ts.

Owner = Annotated[str, Header(alias="X-Owner", min_length=1)]
VisitorIp = Annotated[str | None, Header(alias="X-Visitor-IP")]

app = FastAPI(title="Sentra")


@app.post("/scans", status_code=201)
async def create_scan(request: Request, owner: Owner, visitor_ip: VisitorIp = None):
    """The request body is the APK file itself."""
    # There is no address when Sentra runs on your own computer, so there is no limit either.
    if visitor_ip and not scan_limit.may_scan(visitor_ip):
        raise HTTPException(429, "You have used all your scans for now. Please try again in an hour.")

    with tempfile.NamedTemporaryFile(suffix=".apk") as file:  # Deleted at the end, even after an error.
        size = 0
        async for part in request.stream():
            size += len(part)
            if size > MAX_UPLOAD_SIZE:
                raise HTTPException(413, "This file is too big. The limit is 50 MB.")
            file.write(part)
        file.flush()

        try:
            report = await run_in_threadpool(scan_safely, file.name)
        except BadApkError as error:
            raise HTTPException(422, str(error)) from error

    return {"id": await run_in_threadpool(database.save_report, owner, report)}


@app.get("/scans")
def list_scans(owner: Owner):
    return database.get_scans(owner)


@app.get("/scans/{scan_id}")
def read_scan(scan_id: str, owner: Owner):
    report = database.get_report(owner, scan_id)
    if report is None:
        raise HTTPException(404, "Report not found.")
    return report


@app.delete("/scans/{scan_id}", status_code=204)
def delete_scan(scan_id: str, owner: Owner):
    if not database.delete_report(owner, scan_id):
        raise HTTPException(404, "Report not found.")
