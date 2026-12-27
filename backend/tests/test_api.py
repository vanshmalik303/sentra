import os
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from vercel.blob import BlobNotFoundError
from vercel.blob import sync as blob

import api
import database
import scan_limit

REPORT = {"appName": "Demo", "packageName": "com.example.demo", "version": "1.0",
          "scannedAt": "2026-12-27", "score": 85, "findings": [{"id": "debug-mode"}]}
ME = {"X-Owner": "me"}
SOMEONE_ELSE = {"X-Owner": "someone-else"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE", str(tmp_path / "test.db"))
    # Set TEST_DATABASE_URL to run these tests on an empty Postgres database too. They clear its tables!
    monkeypatch.setattr(database, "DATABASE_URL", os.environ.get("TEST_DATABASE_URL"))
    database.run(("DELETE FROM reports", ()), ("DELETE FROM scan_times", ()))
    return TestClient(api.app)


@pytest.fixture
def scan_id(client, monkeypatch):
    monkeypatch.setattr(api, "scan_safely", lambda path: REPORT)
    return client.post("/scans", content=b"the apk", headers=ME).json()["id"]


def test_scans_the_upload_and_deletes_it(client, monkeypatch):
    seen = {}

    def fake_scan(path):
        seen["path"] = path
        with open(path, "rb") as file:
            seen["content"] = file.read()
        return REPORT

    monkeypatch.setattr(api, "scan_safely", fake_scan)
    response = client.post("/scans", content=b"the apk", headers=ME)

    assert response.status_code == 201
    assert seen["content"] == b"the apk"
    assert not os.path.exists(seen["path"])


def test_explains_why_a_file_cannot_be_scanned(client):
    response = client.post("/scans", content=b"not an apk", headers=ME)
    assert response.status_code == 422
    assert response.json() == {"detail": "This file is not an APK."}
    assert client.get("/scans", headers=ME).json() == []


def test_refuses_a_file_that_is_too_big(client, monkeypatch):
    monkeypatch.setattr(api, "MAX_UPLOAD_SIZE", 5)
    assert client.post("/scans", content=b"123456", headers=ME).status_code == 413


def test_saves_the_report(client, scan_id):
    assert client.get(f"/scans/{scan_id}", headers=ME).json() == REPORT

    [row] = client.get("/scans", headers=ME).json()
    assert row["id"] == scan_id
    assert row["score"] == 85
    assert "findings" not in row


def test_the_newest_scan_comes_first(client, scan_id):
    newest = client.post("/scans", content=b"the apk", headers=ME).json()["id"]
    assert [row["id"] for row in client.get("/scans", headers=ME).json()] == [newest, scan_id]


def test_nobody_else_can_see_the_report(client, scan_id):
    assert client.get(f"/scans/{scan_id}", headers=SOMEONE_ELSE).status_code == 404
    assert client.get("/scans", headers=SOMEONE_ELSE).json() == []
    assert client.get("/scans").status_code == 422  # No owner at all.


def test_deletes_a_report(client, scan_id):
    assert client.delete(f"/scans/{scan_id}", headers=ME).status_code == 204
    assert client.get(f"/scans/{scan_id}", headers=ME).status_code == 404
    assert client.delete(f"/scans/{scan_id}", headers=ME).status_code == 404


def test_nobody_else_can_delete_the_report(client, scan_id):
    assert client.delete(f"/scans/{scan_id}", headers=SOMEONE_ELSE).status_code == 404
    assert client.get(f"/scans/{scan_id}", headers=ME).status_code == 200


@pytest.fixture
def clock(client, monkeypatch):
    now = [1_000_000.0]
    monkeypatch.setattr(api, "scan_safely", lambda path: REPORT)
    monkeypatch.setattr(scan_limit.time, "time", lambda: now[0])
    return now


def scan_from(client, ip):
    return client.post("/scans", content=b"the apk", headers={**ME, "X-Visitor-IP": ip}).status_code


def test_limits_the_scans_of_one_visitor(client, clock):
    limit = scan_limit.MAX_SCANS_AN_HOUR
    assert [scan_from(client, "1.1.1.1") for _ in range(limit)] == [201] * limit
    assert scan_from(client, "1.1.1.1") == 429
    assert scan_from(client, "2.2.2.2") == 201

    clock[0] += scan_limit.ONE_HOUR
    assert scan_from(client, "1.1.1.1") == 201


def test_limits_the_scans_of_everyone_in_a_day(client, clock, monkeypatch):
    monkeypatch.setattr(scan_limit, "MAX_SCANS_A_DAY", 3)
    assert [scan_from(client, f"1.1.1.{n}") for n in range(4)] == [201, 201, 201, 429]
    assert client.post("/uploads", headers={"X-Visitor-IP": "9.9.9.9"}).status_code == 429

    clock[0] += scan_limit.ONE_DAY
    assert client.post("/uploads", headers={"X-Visitor-IP": "9.9.9.9"}).status_code == 204


PATHNAME = "uploads/0b0f4c1e-1111-4222-8333-444455556666.apk"


@pytest.fixture
def storage(monkeypatch):
    """Stands in for Vercel Blob."""
    files = {PATHNAME: b"the apk"}

    @contextmanager
    def stream_blob(pathname, access):
        if pathname not in files:
            raise BlobNotFoundError()
        yield [files[pathname][:3], files[pathname][3:]]

    monkeypatch.setattr(blob, "stream_blob", stream_blob)
    monkeypatch.setattr(blob, "delete_blob", lambda pathname: files.pop(pathname, None))
    return files


def test_scans_an_upload_from_the_storage_and_deletes_it(client, storage, monkeypatch):
    seen = []

    def fake_scan(path):
        with open(path, "rb") as file:
            seen.append(file.read())
        return REPORT

    monkeypatch.setattr(api, "scan_safely", fake_scan)
    response = client.post("/scans/from-upload", json={"pathname": PATHNAME}, headers=ME)
    assert response.status_code == 201
    assert client.get(f"/scans/{response.json()['id']}", headers=ME).json() == REPORT
    assert seen == [b"the apk"]
    assert storage == {}
    assert client.post("/scans/from-upload", json={"pathname": PATHNAME}, headers=ME).status_code == 404


def test_deletes_a_bad_upload_too(client, storage):
    response = client.post("/scans/from-upload", json={"pathname": PATHNAME}, headers=ME)
    assert response.json() == {"detail": "This file is not an APK."}
    assert storage == {}


@pytest.mark.parametrize(
    "pathname", ["", "secret.txt", "uploads/../secret.txt", PATHNAME + "/x", "https://evil.example/a.apk"]
)
def test_only_reads_uploads_from_the_storage(client, storage, pathname):
    response = client.post("/scans/from-upload", json={"pathname": pathname}, headers=ME)
    assert response.status_code == 422
    assert PATHNAME in storage
