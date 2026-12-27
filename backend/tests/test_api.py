import os

import pytest
from fastapi.testclient import TestClient

import api

REPORT = {"appName": "Demo", "packageName": "com.example.demo", "version": "1.0",
          "scannedAt": "2026-12-27", "score": 100, "findings": []}


@pytest.fixture
def client():
    return TestClient(api.app)


def test_scans_the_upload_and_deletes_it(client, monkeypatch):
    seen = {}

    def fake_scan(path):
        seen["path"] = path
        with open(path, "rb") as file:
            seen["content"] = file.read()
        return REPORT

    monkeypatch.setattr(api, "scan_safely", fake_scan)
    response = client.post("/scans", content=b"the apk")

    assert response.status_code == 200
    assert response.json()["appName"] == "Demo"
    assert seen["content"] == b"the apk"
    assert not os.path.exists(seen["path"])


def test_explains_why_a_file_cannot_be_scanned(client):
    response = client.post("/scans", content=b"not an apk")
    assert response.status_code == 422
    assert response.json() == {"detail": "This file is not an APK."}


def test_refuses_a_file_that_is_too_big(client, monkeypatch):
    monkeypatch.setattr(api, "MAX_UPLOAD_SIZE", 5)
    assert client.post("/scans", content=b"123456").status_code == 413
    assert client.post("/scans", content=b"").status_code == 422
