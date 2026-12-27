import os

import pytest
from fastapi.testclient import TestClient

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


def test_limits_the_scans_of_one_visitor(client, monkeypatch):
    now = [0]
    monkeypatch.setattr(api, "scan_safely", lambda path: REPORT)
    monkeypatch.setattr(scan_limit, "scan_times", {})
    monkeypatch.setattr(scan_limit.time, "monotonic", lambda: now[0])

    def scan(ip):
        return client.post("/scans", content=b"the apk", headers={**ME, "X-Visitor-IP": ip}).status_code

    assert [scan("1.1.1.1") for _ in range(scan_limit.MAX_SCANS)] == [201] * scan_limit.MAX_SCANS
    assert scan("1.1.1.1") == 429
    assert scan("2.2.2.2") == 201

    now[0] = scan_limit.ONE_HOUR
    assert scan("1.1.1.1") == 201
    assert list(scan_limit.scan_times) == ["1.1.1.1"]  # Old visitors are forgotten.
