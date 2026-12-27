"""The API that the website talks to.  Run it with: uvicorn api:app

Only the website should be able to reach this API. It tells us who the visitor is in the
X-Owner and X-Visitor-IP headers, and we trust it.

On your own computer, the website sends the APK here directly. Online, Vercel does not allow big
requests, so the browser puts the APK in Vercel Blob first and we fetch it from there.
"""

import contextlib
import tempfile
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

import database
import scan_limit
from scanner.open_apk import BadApkError
from scanner.safe_scan import scan_safely

MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # The website checks the same limit in web/lib/apk-file.ts.

Owner = Annotated[str, Header(alias="X-Owner", min_length=1)]
VisitorIp = Annotated[str | None, Header(alias="X-Visitor-IP")]

app = FastAPI(title="Sentra")


class Upload(BaseModel):
    # The website makes these names. Anything else in the storage is off limits.
    pathname: str = Field(pattern=r"^uploads/[0-9a-f-]{36}\.apk$")


@app.post("/scans", status_code=201)
async def create_scan(request: Request, owner: Owner, visitor_ip: VisitorIp = None):
    """The request body is the APK file itself."""
    await run_in_threadpool(check_limit, visitor_ip)

    with tempfile.NamedTemporaryFile(suffix=".apk") as file:  # Deleted at the end, even after an error.
        size = 0
        async for part in request.stream():
            size += len(part)
            if size > MAX_UPLOAD_SIZE:
                raise HTTPException(413, "This file is too big. The limit is 50 MB.")
            file.write(part)
        file.flush()
        return await run_in_threadpool(scan_and_save, file.name, owner)


@app.post("/uploads", status_code=204)
def allow_upload(visitor_ip: VisitorIp = None):
    """The website asks this before it lets a browser put a file in the storage."""
    check_limit(visitor_ip)


@app.post("/scans/from-upload", status_code=201)
def create_scan_from_upload(upload: Upload, owner: Owner):
    from vercel.blob import BlobError, BlobNotFoundError  # Only needed online.
    from vercel.blob import sync as blob

    try:
        with tempfile.NamedTemporaryFile(suffix=".apk") as file:
            with blob.stream_blob(upload.pathname, access="private") as download:
                for part in download:
                    file.write(part)
            file.flush()
            return scan_and_save(file.name, owner)
    except BlobNotFoundError as error:
        raise HTTPException(404, "The upload was not found. Please try again.") from error
    finally:
        # If this fails, the storage still deletes the file after a day (see web/app/api/uploads/route.ts).
        with contextlib.suppress(BlobError):
            blob.delete_blob(upload.pathname)


def check_limit(visitor_ip):
    # There is no address when Sentra runs on your own computer, so there is no limit either.
    refusal = scan_limit.get_refusal(visitor_ip) if visitor_ip else None
    if refusal:
        raise HTTPException(429, refusal)


def scan_and_save(path, owner):
    try:
        report = scan_safely(path)
    except BadApkError as error:
        raise HTTPException(422, str(error)) from error
    return {"id": database.save_report(owner, report)}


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
